"""Stateless functional gauge / radial homeomorphism maps (pure PyTorch)."""

from __future__ import annotations

from collections.abc import Callable

import torch


def _safe_norm_and_unit(v: torch.Tensor, eps: float = 1e-12) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Compute (norm, unit_dir, nonzero_mask) without NaN gradients at v == 0."""
    norm_sq = (v * v).sum(dim=-1, keepdim=True)
    nonzero = norm_sq > (eps * eps)
    e1 = torch.zeros_like(v)
    e1[..., 0] = 1.0
    v_safe = torch.where(nonzero, v, e1)
    r_safe = torch.linalg.norm(v_safe, dim=-1, keepdim=True)
    r = torch.where(nonzero, r_safe, torch.zeros_like(r_safe))
    u = v_safe / r_safe
    return r, u, nonzero


def gauge_map(
    z: torch.Tensor,
    center: torch.Tensor,
    boundary_distance_fn: Callable[[torch.Tensor], torch.Tensor],
    eps: float = 1e-12,
) -> torch.Tensor:
    """Map reference-ball coordinates z (||z|| <= 1) into K via radial gauge scaling.

    Phi(r * u) = center + r * R(u) * u,   Phi(0) = center.
    Uses NaN-safe norm masking so autograd remains finite at z == 0.
    """
    r, u, nonzero = _safe_norm_and_unit(z, eps=eps)
    R = boundary_distance_fn(u)
    if R.ndim == z.ndim - 1:
        R = R.unsqueeze(-1)
    scaled = torch.where(nonzero, r * R * u, torch.zeros_like(z))
    return center + scaled


def inverse_gauge_map(
    y: torch.Tensor,
    center: torch.Tensor,
    boundary_distance_fn: Callable[[torch.Tensor], torch.Tensor],
    eps: float = 1e-12,
) -> torch.Tensor:
    """Map feasible points y in K back to reference-ball coordinates z in B(0, 1)."""
    delta = y - center
    dist, u, nonzero = _safe_norm_and_unit(delta, eps=eps)
    R = boundary_distance_fn(u)
    if R.ndim == y.ndim - 1:
        R = R.unsqueeze(-1)
    z = (dist / R.clamp_min(eps)) * u
    return torch.where(nonzero, z, torch.zeros_like(y))


def squash_to_ball(u: torch.Tensor, eps: float = 1e-12) -> torch.Tensor:
    """Smoothly map unconstrained R^d into the open unit L2 ball: tanh(||u||) * u / ||u||."""
    r, _, nonzero = _safe_norm_and_unit(u, eps=eps)
    r_safe = torch.where(nonzero, r, torch.ones_like(r))
    factor = torch.where(nonzero, torch.tanh(r_safe) / r_safe, torch.ones_like(r_safe))
    return u * factor
