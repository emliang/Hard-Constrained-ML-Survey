"""Stateless functional projection operators (single-file portable, pure PyTorch)."""

from __future__ import annotations

import math

import torch


def project_box(
    y: torch.Tensor,
    low: torch.Tensor | float,
    high: torch.Tensor | float,
) -> torch.Tensor:
    """Exact Euclidean projection onto [low, high]."""
    return torch.clamp(y, min=low, max=high)


def project_ball(
    y: torch.Tensor,
    radius: float | torch.Tensor = 1.0,
    center: torch.Tensor | None = None,
    eps: float = 1e-12,
) -> torch.Tensor:
    """Exact Euclidean projection onto the closed L2 ball B(center, radius)."""
    delta = y if center is None else (y - center)
    norm = torch.linalg.norm(delta, dim=-1, keepdim=True)
    scale = torch.clamp(radius / norm.clamp_min(eps), max=1.0)
    proj = delta * scale
    return proj if center is None else (center + proj)


def project_halfspace(
    y: torch.Tensor,
    normal: torch.Tensor,
    rhs: float | torch.Tensor,
    eps: float = 1e-12,
) -> torch.Tensor:
    """Exact Euclidean projection onto {z : normal^T z <= rhs}."""
    n = normal.to(dtype=y.dtype, device=y.device)
    denom = (n * n).sum(dim=-1, keepdim=True).clamp_min(eps)
    dot = (y * n).sum(dim=-1, keepdim=True)
    excess = torch.relu(dot - rhs)
    return y - (excess / denom) * n


def project_simplex(y: torch.Tensor, total: float = 1.0) -> torch.Tensor:
    """Exact Euclidean projection onto {z >= 0 : sum(z) = total} (Duchi et al., 2008).

    Supports arbitrary leading batch dimensions (*batch, d) and is piecewise differentiable.
    """
    d = y.shape[-1]
    u, _ = torch.sort(y, dim=-1, descending=True)
    cssv = torch.cumsum(u, dim=-1) - total
    ind = torch.arange(1, d + 1, device=y.device, dtype=y.dtype)
    cond = u - cssv / ind > 0
    # Largest index where cond holds
    rho = cond.to(torch.long).sum(dim=-1, keepdim=True).clamp_min(1)
    theta = torch.gather(cssv, -1, rho - 1) / rho.to(y.dtype)
    return torch.relu(y - theta)


def project_budget_simplex(y: torch.Tensor, budget: float = 1.0) -> torch.Tensor:
    """Exact Euclidean projection onto {z >= 0 : sum(z) <= budget}."""
    pos = torch.relu(y)
    in_budget = pos.sum(dim=-1, keepdim=True) <= budget
    on_face = project_simplex(y, total=budget)
    return torch.where(in_budget, pos, on_face)


def project_affine_eq(
    y: torch.Tensor,
    A: torch.Tensor,
    b: torch.Tensor,
    rcond: float | None = None,
    *,
    tol: float = 1e-6,
) -> torch.Tensor:
    """Project onto a consistent affine system A z = b using a float64 correction.

    The result keeps the input dtype and device. The device must support float64.
    The default rank cutoff follows the working dtype. Raise if any returned
    point would violate the original equations by more than the absolute tolerance.
    """
    if not y.is_floating_point():
        raise TypeError("Affine projection expects real floating-point inputs.")
    if not math.isfinite(tol) or tol < 0:
        raise ValueError("Affine projection tolerance must be finite and nonnegative.")
    y_work = y.to(torch.float64)
    A_t = A.to(y_work)
    b_t = b.to(y_work)
    pinv = torch.linalg.pinv(A_t, rtol=rcond)
    # y: (*batch, n), A_t: (m, n), b_t: (m,)
    res = torch.matmul(y_work, A_t.transpose(-1, -2)) - b_t
    projected = (y_work - torch.matmul(res, pinv.transpose(-1, -2))).to(y.dtype)
    with torch.no_grad():
        returned_residual = (projected.to(y_work) @ A_t.T - b_t).abs()
        if not bool((returned_residual <= tol).all()):
            worst = returned_residual.max().item()
            raise ValueError(f"Affine projection residual {worst:.3g} exceeds tolerance {tol:.3g}.")
    return projected


def project_dykstra(
    y: torch.Tensor,
    projectors: list,
    iters: int = 20,
) -> torch.Tensor:
    """Unrolled Dykstra projection onto the intersection of closed convex sets."""
    x = y
    increments = [torch.zeros_like(y) for _ in projectors]
    for _ in range(iters):
        for i, proj in enumerate(projectors):
            z = proj(x + increments[i])
            increments[i] = x + increments[i] - z
            x = z
    return x
