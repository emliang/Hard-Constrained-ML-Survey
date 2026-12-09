"""Four-axis evaluation metrics matching the Hard-Constrained ML Survey contract."""

from __future__ import annotations

import torch

from ..constraints.base import ConstraintSet
from ..spec import EvalRecord, GuaranteeSpec


@torch.no_grad()
def constraint_metrics(
    y: torch.Tensor,
    constraint: ConstraintSet,
    x: torch.Tensor | None = None,
    tol: float = 1e-6,
) -> dict[str, float]:
    res = constraint.residual(y, x)
    return {
        "max_violation": float(res.max().item()),
        "mean_violation": float(res.mean().item()),
        "feasible_rate": float((res <= tol).to(torch.float32).mean().item()),
    }


@torch.no_grad()
def sliced_w2(
    samples: torch.Tensor,
    target: torch.Tensor,
    num_projections: int = 64,
    seed: int = 0,
) -> float:
    """Pure-PyTorch Sliced Wasserstein-2 distance for evaluating sample distribution fidelity."""
    n = min(samples.shape[0], target.shape[0])
    dtype = torch.float64 if torch.float64 in (samples.dtype, target.dtype) else torch.float32
    s = samples[:n].to(dtype)
    t = target[:n].to(dtype)
    d = s.shape[-1]
    gen = torch.Generator(device=s.device).manual_seed(seed)
    dirs = torch.randn((num_projections, d), generator=gen, device=s.device, dtype=s.dtype)
    dirs = dirs / torch.linalg.norm(dirs, dim=-1, keepdim=True).clamp_min(1e-12)
    proj_s = torch.sort(s @ dirs.T, dim=0).values
    proj_t = torch.sort(t @ dirs.T, dim=0).values
    return float(torch.sqrt(((proj_s - proj_t) ** 2).mean()).item())


@torch.no_grad()
def evaluate_prediction(
    *,
    benchmark: str,
    method: str,
    spec: GuaranteeSpec,
    y_pred: torch.Tensor,
    y_true: torch.Tensor,
    constraint: ConstraintSet,
    x: torch.Tensor | None = None,
    tol: float = 1e-6,
    train_seconds: float = 0.0,
    infer_ms_per_sample: float = 0.0,
    oracle_calls_per_sample: float = 0.0,
    solver_failure_rate: float = 0.0,
    seed: int = 0,
) -> EvalRecord:
    cm = constraint_metrics(y_pred, constraint, x=x, tol=tol)
    mse = float(((y_pred - y_true) ** 2).mean().item())
    mae = float((y_pred - y_true).abs().mean().item())
    return EvalRecord(
        benchmark=benchmark,
        method=method,
        spec=spec,
        tolerance=tol,
        max_violation=cm["max_violation"],
        mean_violation=cm["mean_violation"],
        feasible_rate=cm["feasible_rate"],
        solver_failure_rate=solver_failure_rate,
        utility_metrics={"mse": mse, "mae": mae},
        train_seconds=train_seconds,
        infer_ms_per_sample=infer_ms_per_sample,
        oracle_calls_per_sample=oracle_calls_per_sample,
        seed=seed,
        device=str(y_pred.device),
        torch_version=torch.__version__,
    )


@torch.no_grad()
def evaluate_generation(
    *,
    benchmark: str,
    method: str,
    spec: GuaranteeSpec,
    samples: torch.Tensor,
    target_samples: torch.Tensor,
    constraint: ConstraintSet,
    tol: float = 1e-6,
    train_seconds: float = 0.0,
    infer_ms_per_sample: float = 0.0,
    oracle_calls_per_sample: float = 0.0,
    solver_failure_rate: float = 0.0,
    seed: int = 0,
) -> EvalRecord:
    cm = constraint_metrics(samples, constraint, tol=tol)
    sw2 = sliced_w2(samples, target_samples, seed=seed)
    # Angular coverage (std of sample angles) to catch mode collapse
    angles = torch.atan2(samples[:, 1], samples[:, 0])
    angular_std = float(angles.std().item())
    return EvalRecord(
        benchmark=benchmark,
        method=method,
        spec=spec,
        tolerance=tol,
        max_violation=cm["max_violation"],
        mean_violation=cm["mean_violation"],
        feasible_rate=cm["feasible_rate"],
        solver_failure_rate=solver_failure_rate,
        utility_metrics={"sliced_w2": sw2, "angular_std": angular_std},
        train_seconds=train_seconds,
        infer_ms_per_sample=infer_ms_per_sample,
        oracle_calls_per_sample=oracle_calls_per_sample,
        seed=seed,
        device=str(samples.device),
        torch_version=torch.__version__,
    )
