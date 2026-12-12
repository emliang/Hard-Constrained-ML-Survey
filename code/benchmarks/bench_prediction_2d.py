#!/usr/bin/env python3
"""Compare prediction pipelines on selectable planar constraints."""

from __future__ import annotations

import argparse
import pathlib
import time
from dataclasses import replace

import torch
import torch.nn as nn

from hcml.constraints import Annulus, PlanarConvexSet, SupportsBoundaryRay, SupportsProjection
from hcml.eval import evaluate_prediction, render_markdown_table, save_records_json
from hcml.prediction import (
    AnnulusPolarHead,
    DifferentiableProjectionLayer,
    GaugeParameterization,
    PostHocProjection,
    PrimalDualLoss,
    RadialRepairPostProcess,
    SoftPenaltyLoss,
    UnrolledRepairLayer,
)
from hcml.spec import GuaranteeSpec

from _domains import DOMAINS, artifact_names, make_domain
from _timing import DTYPE, benchmark_metadata, measure_inference, single_threaded_cpu

RESULTS = pathlib.Path(__file__).resolve().parent.parent / "results"


def make_dataset(constraint: SupportsProjection, n: int, seed: int) -> tuple[torch.Tensor, torch.Tensor]:
    """Input x in R^4 -> optimal feasible decision y* = Pi_K(target(x)), often on the boundary."""
    gen = torch.Generator().manual_seed(seed)
    x = torch.randn((n, 4), generator=gen, dtype=DTYPE)
    raw = torch.stack(
        [
            0.9 * torch.sin(x[:, 0]) + 0.6 * x[:, 1] + 0.35,
            0.9 * torch.cos(x[:, 2]) + 0.6 * x[:, 3] + 0.35,
        ],
        dim=-1,
    )
    y_star = constraint.project(raw)
    return x, y_star


def make_backbone(seed: int) -> nn.Module:
    torch.manual_seed(seed)
    return nn.Sequential(
        nn.Linear(4, 64, dtype=DTYPE),
        nn.SiLU(),
        nn.Linear(64, 64, dtype=DTYPE),
        nn.SiLU(),
        nn.Linear(64, 2, dtype=DTYPE),
    )


@single_threaded_cpu()
def run_benchmark(seed: int = 42, epochs: int = 160, tol: float = 1e-6, *, domain: str = "clipped-disk") -> list:
    stem, benchmark = artifact_names("prediction", domain)
    constraint, geometry = make_domain(domain)
    numeric_projection = isinstance(constraint, PlanarConvexSet)
    x_tr, y_tr = make_dataset(constraint, n=1200, seed=seed)
    x_te, y_te = make_dataset(constraint, n=800, seed=seed + 1)

    records = []
    saved_preds: dict[str, torch.Tensor] = {}

    def time_eval(
        model, method: str, spec: GuaranteeSpec, train_s: float, oracle_calls: float, enforce=None,
    ) -> None:
        model.eval()
        if enforce is not None:
            enforce.eval()

        def predict():
            raw = model(x_te)
            return raw if enforce is None else enforce(raw).y

        y_pred, infer_ms = measure_inference(predict, x_te.shape[0])
        saved_preds[method] = y_pred.detach().cpu()
        record = evaluate_prediction(
            benchmark=benchmark,
            method=method,
            spec=spec,
            y_pred=y_pred,
            y_true=y_te,
            constraint=constraint,
            x=x_te,
            tol=tol,
            train_seconds=train_s,
            infer_ms_per_sample=infer_ms,
            oracle_calls_per_sample=oracle_calls,
            seed=seed,
        )
        if spec.guarantee_basis == "solver_tolerance":
            record.solver_failure_rate = 1.0 - record.feasible_rate
        record.extra.update(benchmark_metadata(x_te.shape[0]))
        record.extra.update({"train_size": x_tr.shape[0], "train_epochs": epochs, "network": "MLP 4-64-64-2"})
        records.append(record)

    # 1. Unconstrained baseline + 6. Post-Hoc Projection (shares unconstrained backbone)
    base = make_backbone(seed)
    opt = torch.optim.Adam(base.parameters(), lr=3e-3)
    t0 = time.perf_counter()
    for _ in range(epochs):
        opt.zero_grad()
        loss = ((base(x_tr) - y_tr) ** 2).mean()
        loss.backward()
        opt.step()
    base_train_s = time.perf_counter() - t0

    base_spec = GuaranteeSpec(
        name="Unconstrained MLP",
        family="baseline",
        guarantee_basis="empirical",
        backward_mode="exact_autodiff",
        scope_assumptions="Unconstrained baseline.",
    )
    time_eval(base, "Unconstrained MLP", base_spec, base_train_s, oracle_calls=0.0)

    post = PostHocProjection(constraint)
    post_spec = post.spec
    if numeric_projection:
        post_spec = replace(
            post_spec, guarantee_basis="solver_tolerance",
            scope_assumptions="Forward-only numerical projection; check the returned residual.",
        )
    time_eval(base, "Post-Hoc Projection (2.4.2)", post_spec, base_train_s, 1.0, enforce=post)

    # Same forward iterations as the trained layer below, but no repair during fitting.
    repair = UnrolledRepairLayer(constraint, steps=12, step_size=0.8, tol=tol)
    repair_spec = replace(
        repair.spec, name="Post-hoc residual descent", family="2.4", backward_mode="none_posthoc",
    )
    time_eval(base, repair_spec.name, repair_spec, base_train_s, repair.steps + 1.0, enforce=repair)
    records[-1].extra.update(repair_steps=repair.steps, repair_step_size=repair.step_size)

    if isinstance(constraint, SupportsBoundaryRay):
        radial = RadialRepairPostProcess(constraint)
        time_eval(base, "Radial Repair (2.4.3)", radial.spec, base_train_s, 1.0, enforce=radial)

    # 2. Soft-Penalty Training (2.1.1)
    m_sp = make_backbone(seed)
    sp_loss = SoftPenaltyLoss(weight=25.0, power=2.0)
    opt = torch.optim.Adam(m_sp.parameters(), lr=3e-3)
    t0 = time.perf_counter()
    for _ in range(epochs):
        opt.zero_grad()
        yp = m_sp(x_tr)
        task = ((yp - y_tr) ** 2).mean()
        loss = sp_loss(yp, task, constraint, x_tr)
        loss.backward()
        opt.step()
    t_sp = time.perf_counter() - t0
    time_eval(m_sp, "Soft-Penalty Training (2.1.1)", sp_loss.SPEC, t_sp, oracle_calls=0.0)
    penalty_proj_spec = replace(
        post_spec,
        name="Soft Penalty + Post-Hoc Projection",
        family="2.5",
        required_oracles=("residual", "project"),
        scope_assumptions=(
            "Reuses the soft-penalty predictor and the post-hoc baseline's projection oracle. "
            + ("Check the returned residual." if numeric_projection else "Feasibility comes from exact projection.")
        ),
    )
    time_eval(m_sp, "Soft Penalty + Projection (2.5)", penalty_proj_spec, t_sp, 1.0, enforce=post)

    # 3. Primal-Dual Lagrangian (2.1.2)
    m_pd = make_backbone(seed)
    pd_loss = PrimalDualLoss(dual_lr=2.0, rho=10.0, init_lambda=1.0)
    opt = torch.optim.Adam(m_pd.parameters(), lr=3e-3)
    t0 = time.perf_counter()
    for _ in range(epochs):
        opt.zero_grad()
        yp = m_pd(x_tr)
        task = ((yp - y_tr) ** 2).mean()
        loss, mean_v = pd_loss(yp, task, constraint, x_tr)
        loss.backward()
        opt.step()
        pd_loss.step_dual(mean_v)
    t_pd = time.perf_counter() - t0
    time_eval(m_pd, "Primal-Dual Lagrangian (2.1.2)", pd_loss.SPEC, t_pd, oracle_calls=0.0)

    hybrid_spec = replace(
        post_spec,
        name="Hybrid Primal-Dual + Projection",
        family="2.5",
        backward_mode="none_posthoc",
        required_oracles=("residual", "project"),
        scope_assumptions="Same primal-dual predictor as the raw baseline. " + post_spec.scope_assumptions,
    )
    time_eval(m_pd, "Hybrid Primal-Dual + Proj (2.5)", hybrid_spec, t_pd, 1.0, enforce=post)

    # 3b. Unrolled Gradient Repair Layer (2.2.3)
    m_ur = make_backbone(seed)
    ur_layer = UnrolledRepairLayer(constraint, steps=repair.steps, step_size=repair.step_size, tol=tol)
    opt = torch.optim.Adam(m_ur.parameters(), lr=3e-3)
    t0 = time.perf_counter()
    for _ in range(epochs):
        opt.zero_grad()
        yp = ur_layer(m_ur(x_tr)).y
        loss = ((yp - y_tr) ** 2).mean()
        loss.backward()
        opt.step()
    t_ur = time.perf_counter() - t0
    time_eval(m_ur, "Unrolled Repair Layer (2.2.3)", ur_layer.spec, t_ur,
              ur_layer.steps + 1.0, enforce=ur_layer)

    if not numeric_projection:
        # 4. Differentiable Projection Layer (2.2.1, exact autodiff)
        m_dp = make_backbone(seed)
        dp_layer = DifferentiableProjectionLayer(constraint, backward_mode="exact_autodiff")
        opt = torch.optim.Adam(m_dp.parameters(), lr=3e-3)
        t0 = time.perf_counter()
        for _ in range(epochs):
            opt.zero_grad()
            yp = dp_layer(m_dp(x_tr)).y
            loss = ((yp - y_tr) ** 2).mean()
            loss.backward()
            opt.step()
        t_dp = time.perf_counter() - t0
        dp_spec = dp_layer.spec
        if domain == "annulus":
            dp_spec = replace(
                dp_spec,
                scope_assumptions="Exact ring projection makes the returned point feasible. "
                                  "Autodiff follows the implemented branch at the origin and active-radius transitions.",
            )
        time_eval(m_dp, "Diff. Projection Layer (2.2.1)", dp_spec, t_dp, 1.0, enforce=dp_layer)

    if isinstance(constraint, Annulus):
        head, name = AnnulusPolarHead(constraint), "Annulus Polar Head (2.3)"
    else:
        head, name = GaugeParameterization(constraint), "Gauge Parameterization (2.3.3)"
    model = make_backbone(seed)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    t0 = time.perf_counter()
    for _ in range(epochs):
        opt.zero_grad()
        yp = head(model(x_tr)).y
        loss = ((yp - y_tr) ** 2).mean()
        loss.backward()
        opt.step()
    time_eval(model, name, head.spec, time.perf_counter() - t0, 1.0, enforce=head)

    save_records_json(records, RESULTS / f"{stem}.json")
    torch.save(
        {
            "constraint": geometry,
            "y_true": y_te.detach().cpu(),
            "predictions": saved_preds,
            "seed": seed,
            "tol": tol,
        },
        RESULTS / f"{stem}_outputs.pt",
    )
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", choices=DOMAINS, default="clipped-disk")
    domain = parser.parse_args().domain
    recs = run_benchmark(domain=domain)
    print(render_markdown_table([r.to_dict() for r in recs], utility_key="mse", utility_label="Test MSE"))
    print(f"\nSaved primary JSON records to {RESULTS / (artifact_names('prediction', domain)[0] + '.json')}")
