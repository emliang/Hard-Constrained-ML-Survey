#!/usr/bin/env python3
"""Compare flow matching on selectable planar constraints."""

from __future__ import annotations

import argparse
import math
import pathlib
import time
from dataclasses import replace

import torch

from hcml.constraints import Annulus, AnnulusPolarMap, ConstraintSet, PlanarConvexSet
from hcml.eval import evaluate_generation, render_markdown_table, save_records_json
from hcml.spec import GuaranteeSpec
from hcml.generation import (
    FinalProjectionFlowSampler,
    GuidedFlowSampler,
    InteriorGaugeMap,
    PenaltyFlowLoss,
    ProjectedFlowSampler,
    ReflectedFlowSampler,
    ReparamFlowSampler,
    SMCSearchFlowSampler,
    UnconstrainedFlowSampler,
    VelocityMLP,
    flow_matching_loss,
)

from _domains import DOMAINS, artifact_names, make_domain, sample_convex_target
from _timing import DTYPE, benchmark_metadata, measure_inference, single_threaded_cpu

RESULTS = pathlib.Path(__file__).resolve().parent.parent / "results"


def sample_annulus_target(annulus: Annulus, n: int, seed: int) -> torch.Tensor:
    """Two curved modes concentrated near the inner and outer arcs of the annulus."""
    gen = torch.Generator().manual_seed(seed)
    n1 = n // 2
    n2 = n - n1
    # Mode 1: upper-left arc near inner boundary; Mode 2: lower-right arc near outer boundary
    theta1 = 2.2 + 0.45 * torch.randn((n1,), generator=gen, dtype=DTYPE)
    r1 = torch.clamp(
        annulus.r_inner + 0.25 + 0.18 * torch.randn((n1,), generator=gen, dtype=DTYPE),
        annulus.r_inner + 0.02, annulus.r_outer - 0.02,
    )
    theta2 = -0.6 + 0.45 * torch.randn((n2,), generator=gen, dtype=DTYPE)
    r2 = torch.clamp(
        annulus.r_outer - 0.25 + 0.18 * torch.randn((n2,), generator=gen, dtype=DTYPE),
        annulus.r_inner + 0.02, annulus.r_outer - 0.02,
    )
    theta = torch.cat([theta1, theta2])
    r = torch.cat([r1, r2])
    return torch.stack([r * torch.cos(theta), r * torch.sin(theta)], dim=-1)


def sample_uniform_radial(inner: float, outer: float, n: int, seed: int) -> torch.Tensor:
    gen = torch.Generator().manual_seed(seed)
    u = torch.rand((n,), generator=gen, dtype=DTYPE)
    r = torch.sqrt(u * (outer ** 2 - inner ** 2) + inner ** 2)
    theta = (2.0 * math.pi) * torch.rand((n,), generator=gen, dtype=DTYPE) - math.pi
    return torch.stack([r * torch.cos(theta), r * torch.sin(theta)], dim=-1)


def train_flow(
    x1_data: torch.Tensor,
    prior_fn,
    seed: int,
    steps: int = 450,
    batch_size: int = 256,
    penalty_loss: PenaltyFlowLoss | None = None,
    constraint: ConstraintSet | None = None,
) -> tuple[VelocityMLP, float]:
    torch.manual_seed(seed)
    model = VelocityMLP(dim=2, hidden=64, dtype=DTYPE)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    n = x1_data.shape[0]
    t0 = time.perf_counter()
    for step in range(steps):
        idx = torch.randint(0, n, (batch_size,))
        x1 = x1_data[idx]
        x0 = prior_fn(batch_size, seed + 1000 + step)
        opt.zero_grad()
        if penalty_loss is not None and constraint is not None:
            loss = penalty_loss(model, x1, x0, constraint)
        else:
            loss, _, _ = flow_matching_loss(model, x1, x0)
        loss.backward()
        opt.step()
    return model, time.perf_counter() - t0


@single_threaded_cpu()
def run_benchmark(seed: int = 42, n_eval: int = 800, n_steps: int = 35, tol: float = 1e-6, *, domain: str = "annulus") -> list:
    stem, benchmark = artifact_names("generation", domain)
    constraint, geometry = make_domain(domain)
    ann = Annulus(dim=2, r_inner=1.0, r_outer=2.0)
    radial_case = domain in ("annulus", "disk")
    if radial_case:
        # Preserve the reference law of the original annulus and disk benchmarks.
        x_train = sample_annulus_target(ann, n=2400, seed=seed)
        x_target = sample_annulus_target(ann, n=n_eval, seed=seed + 1)
        target_name = "two arcs supported in the annulus"
    else:
        x_train = sample_convex_target(constraint, 2400, seed, DTYPE)
        x_target = sample_convex_target(constraint, n_eval, seed + 1, DTYPE)
        target_name = "two interior modes in feasible radial coordinates"

    def gaussian_prior(n: int, s: int) -> torch.Tensor:
        g = torch.Generator().manual_seed(s)
        return torch.randn((n, 2), generator=g, dtype=DTYPE)

    def supported_prior(n: int, s: int) -> torch.Tensor:
        return sample_uniform_radial(ann.r_inner if domain == "annulus" else 0.0, ann.r_outer, n, s)

    # Shared base Euclidean flow model (used by Unconstrained, Guided, Projected)
    base_model, base_train_s = train_flow(x_train, gaussian_prior, seed=seed)

    # 3.3.1 Penalty-regularized flow
    pen_loss = PenaltyFlowLoss(penalty_weight=25.0)
    pen_model, pen_train_s = train_flow(
        x_train, gaussian_prior, seed=seed, penalty_loss=pen_loss, constraint=constraint
    )

    # The reflected flow uses a uniform prior on its feasible set.
    if radial_case:
        ref_model, ref_train_s = train_flow(x_train, supported_prior, seed=seed)

    if domain == "annulus":
        pmap, param_name = AnnulusPolarMap(ann), "Polar Param. Flow (3.3.3)"
        param_scope = "Decoded endpoints lie in the annulus; finite logits approach either radius. Angles are periodic."
    else:
        pmap, param_name = InteriorGaugeMap(constraint), "Gauge Param. Flow (3.3.3)"
        param_scope = "Decoded endpoints lie in the convex set using its exact boundary rays. Finite latents approach its boundary."
    z_train = pmap.encode(x_train)
    reconstructed = pmap.decode(z_train)
    torch.testing.assert_close(reconstructed, x_train, rtol=0, atol=1e-12)
    roundtrip_error = (reconstructed - x_train).abs().max().item()
    reparam_model, reparam_train_s = train_flow(z_train, gaussian_prior, seed=seed)

    x0_gauss = gaussian_prior(n_eval, seed + 99)
    x0_supported = supported_prior(n_eval, seed + 99) if radial_case else None

    records = []
    saved_samples: dict[str, torch.Tensor] = {}

    def record_run(name, draw, spec, train_s, *, train_size, updates, steps, prior, space):
        (samples, calls), infer_ms = measure_inference(draw, n_eval)
        if isinstance(constraint, PlanarConvexSet) and "project" in spec.required_oracles:
            spec = replace(
                spec, guarantee_basis="solver_tolerance",
                scope_assumptions="Numerical projection at the selected steps. "
                                  "Check the returned residual; does not guarantee the conditional law.",
            )
        saved_samples[name] = samples.detach().cpu()
        record = evaluate_generation(
            benchmark=benchmark,
            method=name,
            spec=spec,
            samples=samples,
            target_samples=x_target,
            constraint=constraint,
            tol=tol,
            train_seconds=train_s,
            infer_ms_per_sample=infer_ms,
            oracle_calls_per_sample=float(calls),
            seed=seed,
        )
        if spec.guarantee_basis == "solver_tolerance":
            record.solver_failure_rate = 1.0 - record.feasible_rate
        record.extra.update(benchmark_metadata(n_eval))
        record.extra.update({
            "train_size": train_size,
            "train_updates": updates,
            "euler_steps": steps,
            "target": target_name,
            "prior": prior,
            "prior_space": space,
        })
        records.append(record)
        return record

    def eval_sampler(name: str, sampler, model: VelocityMLP, init_x0: torch.Tensor, train_s: float, spec=None) -> None:
        model.eval()
        record = record_run(
            name, lambda: sampler.sample(model, init_x0), spec or sampler.spec, train_s,
            train_size=len(x_train), updates=450, steps=n_steps,
            prior="uniform on the feasible set" if init_x0 is x0_supported else "standard Gaussian",
            space="latent" if isinstance(sampler, ReparamFlowSampler) else "ambient",
        )
        if isinstance(sampler, ReparamFlowSampler):
            record.extra["train_roundtrip_max_abs"] = roundtrip_error
        if isinstance(sampler, GuidedFlowSampler):
            record.extra["guidance_scale"] = sampler.guidance_scale
        elif isinstance(sampler, SMCSearchFlowSampler):
            record.extra.update({
                "particles_per_output": sampler.num_particles,
                "resample_every": sampler.resample_every,
                "smc_beta": sampler.beta,
                "smc_jitter": sampler.jitter,
                "smc_seed": sampler.seed,
            })
        if isinstance(sampler, ProjectedFlowSampler):
            record.extra["project_every"] = sampler.project_every

    prior_spec = GuaranteeSpec(
        name="Projected Gaussian prior", family="baseline", guarantee_basis="by_construction",
        required_oracles=("project",),
        scope_assumptions="Exact projection enforces endpoint feasibility; no target data or learned flow is used.",
    )
    record_run(
        prior_spec.name, lambda: (constraint.project(x0_gauss), 1), prior_spec, 0.0,
        train_size=0, updates=0, steps=0, prior="standard Gaussian", space="ambient",
    )

    unc = UnconstrainedFlowSampler(steps=n_steps)
    eval_sampler("Unconstrained Flow", unc, base_model, x0_gauss, base_train_s)
    final_only = FinalProjectionFlowSampler(constraint, steps=n_steps, name="Final-Only Projection")
    eval_sampler(
        "Final-Only Projection",
        final_only,
        base_model,
        x0_gauss,
        base_train_s,
        spec=replace(final_only.spec, family="3.3.4.restriction"),
    )
    eval_sampler("Penalty Flow (3.3.1)", unc, pen_model, x0_gauss, pen_train_s, spec=pen_loss.SPEC)
    if radial_case:
        eval_sampler("Reflected Flow (3.3.2.1)", ReflectedFlowSampler(constraint, steps=n_steps), ref_model, x0_supported, ref_train_s)
    eval_sampler(
        param_name, ReparamFlowSampler(pmap.decode, steps=n_steps,
                                      scope=param_scope + " No target-law guarantee."),
        reparam_model, x0_gauss, reparam_train_s,
    )
    # Residual-based samplers use the active domain, not the annulus-specific map.
    eval_sampler(
        "Guided Flow (3.3.4.1)",
        GuidedFlowSampler(constraint, guidance_scale=3.0, steps=n_steps),
        base_model,
        x0_gauss,
        base_train_s,
    )
    eval_sampler("Projected Flow (3.3.4.2)", ProjectedFlowSampler(constraint, steps=n_steps, project_every=1), base_model, x0_gauss, base_train_s)
    eval_sampler(
        "Projection every 5 steps (3.3.4.2)", ProjectedFlowSampler(constraint, steps=n_steps, project_every=5),
        base_model, x0_gauss, base_train_s,
    )
    eval_sampler(
        "SMC Particle Search (3.3.4.4)",
        SMCSearchFlowSampler(constraint, steps=n_steps, num_particles=6, beta=15.0, resample_every=7, seed=seed),
        base_model,
        x0_gauss,
        base_train_s,
    )
    eval_sampler(
        "Hybrid Penalty + Proj (3.4)",
        FinalProjectionFlowSampler(constraint, steps=n_steps, name="Hybrid Penalty Flow + Final Projection"),
        pen_model,
        x0_gauss,
        pen_train_s,
    )

    save_records_json(records, RESULTS / f"{stem}.json")
    torch.save(
        {
            "constraint": geometry,
            "target": x_target.detach().cpu(),
            "gaussian_starts": x0_gauss.detach().cpu(),
            "samples": saved_samples,
            "seed": seed,
            "tol": tol,
        },
        RESULTS / f"{stem}_outputs.pt",
    )
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", choices=DOMAINS, default="annulus")
    domain = parser.parse_args().domain
    recs = run_benchmark(domain=domain)
    print(render_markdown_table([r.to_dict() for r in recs], utility_key="sliced_w2", utility_label="Sliced W2 ↓"))
    print(f"\nSaved primary JSON records to {RESULTS / (artifact_names('generation', domain)[0] + '.json')}")
