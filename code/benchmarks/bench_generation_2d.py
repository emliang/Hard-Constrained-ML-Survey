#!/usr/bin/env python3
"""Compare eight flow-matching pipelines on a nonconvex annulus.

Target distribution: bimodal curved crescent inside {1 <= ||x||_2 <= 2} (nonconvex domain).
Persists primary JSON results to code/results/generation_2d.json and prints a 4-axis table.
"""

from __future__ import annotations

import math
import pathlib
import time

import torch

from hcml.constraints import Annulus
from hcml.eval import evaluate_generation, render_markdown_table, save_records_json
from hcml.generation import (
    AnnulusPolarMap,
    FinalProjectionFlowSampler,
    GuidedFlowSampler,
    PenaltyFlowLoss,
    ProjectedFlowSampler,
    ReflectedFlowSampler,
    ReparamFlowSampler,
    SMCSearchFlowSampler,
    UnconstrainedFlowSampler,
    VelocityMLP,
    flow_matching_loss,
)

from _timing import DTYPE, benchmark_metadata, measure_inference, single_threaded_cpu

RESULTS_PATH = pathlib.Path(__file__).resolve().parent.parent / "results" / "generation_2d.json"
OUTPUTS_PATH = pathlib.Path(__file__).resolve().parent.parent / "results" / "generation_2d_outputs.pt"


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


def sample_uniform_annulus(annulus: Annulus, n: int, seed: int) -> torch.Tensor:
    gen = torch.Generator().manual_seed(seed)
    u = torch.rand((n,), generator=gen, dtype=DTYPE)
    r = torch.sqrt(u * (annulus.r_outer ** 2 - annulus.r_inner ** 2) + annulus.r_inner ** 2)
    theta = (2.0 * math.pi) * torch.rand((n,), generator=gen, dtype=DTYPE) - math.pi
    return torch.stack([r * torch.cos(theta), r * torch.sin(theta)], dim=-1)


def train_flow(
    x1_data: torch.Tensor,
    prior_fn,
    seed: int,
    steps: int = 450,
    batch_size: int = 256,
    penalty_loss: PenaltyFlowLoss | None = None,
    constraint: Annulus | None = None,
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
def run_benchmark(seed: int = 42, n_eval: int = 800, n_steps: int = 35, tol: float = 1e-6) -> list:
    ann = Annulus(dim=2, r_inner=1.0, r_outer=2.0)
    x_train = sample_annulus_target(ann, n=2400, seed=seed)
    x_target = sample_annulus_target(ann, n=n_eval, seed=seed + 1)

    def gaussian_prior(n: int, s: int) -> torch.Tensor:
        g = torch.Generator().manual_seed(s)
        return torch.randn((n, 2), generator=g, dtype=DTYPE)

    def annulus_prior(n: int, s: int) -> torch.Tensor:
        return sample_uniform_annulus(ann, n, s)

    # Shared base Euclidean flow model (used by Unconstrained, Guided, Projected)
    base_model, base_train_s = train_flow(x_train, gaussian_prior, seed=seed)

    # 3.3.1 Penalty-regularized flow
    pen_loss = PenaltyFlowLoss(penalty_weight=25.0)
    pen_model, pen_train_s = train_flow(
        x_train, gaussian_prior, seed=seed, penalty_loss=pen_loss, constraint=ann
    )

    # 3.3.2.1 Reflected flow (trained from annulus-supported prior)
    ref_model, ref_train_s = train_flow(x_train, annulus_prior, seed=seed)

    # 3.3.3 Polar parameterization flow (trained in unconstrained polar-logit coordinates)
    pmap = AnnulusPolarMap(ann)
    z_train = pmap.encode(x_train)
    reparam_model, reparam_train_s = train_flow(z_train, gaussian_prior, seed=seed)

    x0_gauss = gaussian_prior(n_eval, seed + 99)
    x0_ann = annulus_prior(n_eval, seed + 99)

    records = []
    saved_samples: dict[str, torch.Tensor] = {}

    def eval_sampler(name: str, sampler, model: VelocityMLP, init_x0: torch.Tensor, train_s: float, spec=None) -> None:
        model.eval()
        (samples, calls), infer_ms = measure_inference(
            lambda: sampler.sample(model, init_x0), init_x0.shape[0],
        )
        saved_samples[name] = samples.detach().cpu()
        record = evaluate_generation(
            benchmark="generation_2d_annulus",
            method=name,
            spec=spec or sampler.spec,
            samples=samples,
            target_samples=x_target,
            constraint=ann,
            tol=tol,
            train_seconds=train_s,
            infer_ms_per_sample=infer_ms,
            oracle_calls_per_sample=float(calls),
            seed=seed,
        )
        record.extra.update(benchmark_metadata(init_x0.shape[0]))
        records.append(record)

    unc = UnconstrainedFlowSampler(steps=n_steps)
    eval_sampler("Unconstrained Flow", unc, base_model, x0_gauss, base_train_s)
    eval_sampler("Penalty Flow (3.3.1)", unc, pen_model, x0_gauss, pen_train_s, spec=pen_loss.SPEC)
    eval_sampler("Reflected Flow (3.3.2.1)", ReflectedFlowSampler(ann, steps=n_steps), ref_model, x0_ann, ref_train_s)
    eval_sampler(
        "Polar Param. Flow (3.3.3)",
        ReparamFlowSampler(
            pmap.decode, steps=n_steps,
            scope="The polar decoder returns a feasible endpoint; periodic angle makes it many-to-one. "
                  "The decoded law is not guaranteed.",
        ),
        reparam_model,
        x0_gauss,
        reparam_train_s,
    )
    eval_sampler("Guided Flow (3.3.4.1)", GuidedFlowSampler(ann, guidance_scale=3.0, steps=n_steps), base_model, x0_gauss, base_train_s)
    eval_sampler("Projected Flow (3.3.4.2)", ProjectedFlowSampler(ann, steps=n_steps, project_every=1), base_model, x0_gauss, base_train_s)
    eval_sampler(
        "SMC Particle Search (3.3.4.4)",
        SMCSearchFlowSampler(ann, steps=n_steps, num_particles=6, beta=15.0, resample_every=7, seed=seed),
        base_model,
        x0_gauss,
        base_train_s,
    )
    eval_sampler(
        "Hybrid Penalty + Proj (3.4)",
        FinalProjectionFlowSampler(ann, steps=n_steps, name="Hybrid Penalty Flow + Final Projection"),
        pen_model,
        x0_gauss,
        pen_train_s,
    )

    save_records_json(records, RESULTS_PATH)
    torch.save(
        {
            "constraint": {"type": "Annulus", "r_inner": ann.r_inner, "r_outer": ann.r_outer},
            "target": x_target.detach().cpu(),
            "samples": saved_samples,
            "seed": seed,
            "tol": tol,
        },
        OUTPUTS_PATH,
    )
    return records


if __name__ == "__main__":
    recs = run_benchmark()
    print(render_markdown_table([r.to_dict() for r in recs], utility_key="sliced_w2", utility_label="Sliced W2 ↓"))
    print(f"\nSaved primary JSON records to {RESULTS_PATH}")
