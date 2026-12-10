#!/usr/bin/env python3
"""Compare nine prediction pipelines on a clipped disk.

Runs on CPU in ~3 seconds, persists primary JSON results to code/results/prediction_2d.json,
and prints a 4-axis comparison table (constraint satisfaction, MSE, latency, guarantee basis).
"""

from __future__ import annotations

import pathlib
import time

import torch
import torch.nn as nn

from hcml.constraints import ClippedDisk
from hcml.eval import evaluate_prediction, render_markdown_table, save_records_json
from hcml.prediction import (
    DifferentiableProjectionLayer,
    GaugeParameterization,
    PostHocProjection,
    PrimalDualLoss,
    RadialRepairPostProcess,
    SoftPenaltyLoss,
    UnrolledRepairLayer,
)
from hcml.spec import GuaranteeSpec

from _timing import DTYPE, benchmark_metadata, measure_inference, single_threaded_cpu

RESULTS_PATH = pathlib.Path(__file__).resolve().parent.parent / "results" / "prediction_2d.json"
OUTPUTS_PATH = pathlib.Path(__file__).resolve().parent.parent / "results" / "prediction_2d_outputs.pt"


def make_dataset(constraint: ClippedDisk, n: int, seed: int) -> tuple[torch.Tensor, torch.Tensor]:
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
def run_benchmark(seed: int = 42, epochs: int = 160, tol: float = 1e-6) -> list:
    constraint = ClippedDisk(radius=1.0, offset=0.55)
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
            benchmark="prediction_2d_clipped_disk",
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
    time_eval(base, "Post-Hoc Projection (2.4.2)", post.spec, base_train_s, 1.0, enforce=post)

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

    hybrid_spec = GuaranteeSpec(
        name="Hybrid Primal-Dual + Projection",
        family="2.5",
        guarantee_basis="by_construction",
        backward_mode="none_posthoc",
        required_oracles=("residual", "project"),
        scope_assumptions="Primal-dual constrained training paired with exact inference-time Euclidean projection.",
    )
    time_eval(m_pd, "Hybrid Primal-Dual + Proj (2.5)", hybrid_spec, t_pd, 1.0, enforce=post)

    # 3b. Unrolled Gradient Repair Layer (2.2.3)
    m_ur = make_backbone(seed)
    ur_layer = UnrolledRepairLayer(constraint, steps=12, step_size=0.8, tol=tol)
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
    time_eval(m_dp, "Diff. Projection Layer (2.2.1)", dp_layer.spec, t_dp, 1.0, enforce=dp_layer)

    # 5. Gauge Feasible-Set Parameterization (2.3.3)
    m_gm = make_backbone(seed)
    gm_layer = GaugeParameterization(constraint)
    opt = torch.optim.Adam(m_gm.parameters(), lr=3e-3)
    t0 = time.perf_counter()
    for _ in range(epochs):
        opt.zero_grad()
        yp = gm_layer(m_gm(x_tr)).y
        loss = ((yp - y_tr) ** 2).mean()
        loss.backward()
        opt.step()
    t_gm = time.perf_counter() - t0
    time_eval(m_gm, "Gauge Parameterization (2.3.3)", gm_layer.spec, t_gm, 1.0, enforce=gm_layer)

    save_records_json(records, RESULTS_PATH)
    torch.save(
        {
            "constraint": {"type": "ClippedDisk", "radius": constraint.radius, "offset": constraint.offset},
            "y_true": y_te.detach().cpu(),
            "predictions": saved_preds,
            "seed": seed,
            "tol": tol,
        },
        OUTPUTS_PATH,
    )
    return records


if __name__ == "__main__":
    recs = run_benchmark()
    print(render_markdown_table([r.to_dict() for r in recs], utility_key="mse", utility_label="Test MSE"))
    print(f"\nSaved primary JSON records to {RESULTS_PATH}")
