"""Minimal shared Flow Matching backbone (velocity network + conditional FM loss)."""

from __future__ import annotations

import torch
import torch.nn as nn


class VelocityMLP(nn.Module):
    """Lightweight time-conditioned velocity network v_theta(x_t, t) for 2D / low-D benchmarks."""

    def __init__(self, dim: int = 2, hidden: int = 64, *, dtype: torch.dtype | None = None) -> None:
        super().__init__()
        self.dim = dim
        self.net = nn.Sequential(
            nn.Linear(dim + 1, hidden, dtype=dtype),
            nn.SiLU(),
            nn.Linear(hidden, hidden, dtype=dtype),
            nn.SiLU(),
            nn.Linear(hidden, dim, dtype=dtype),
        )

    def forward(self, x_t: torch.Tensor, t: torch.Tensor) -> torch.Tensor:
        if t.ndim == x_t.ndim - 1:
            t = t.unsqueeze(-1)
        if t.shape[:-1] != x_t.shape[:-1]:
            t = t.expand(*x_t.shape[:-1], 1)
        return self.net(torch.cat([x_t, t], dim=-1))


def flow_matching_loss(
    model: nn.Module,
    x1: torch.Tensor,
    x0: torch.Tensor,
    t: torch.Tensor | None = None,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Rectified / linear conditional flow matching loss.

    Returns (loss, x_t, x1_hat) where x1_hat = x_t + (1 - t) * v_theta(x_t, t).
    """
    if t is None:
        t = torch.rand(x1.shape[:-1] + (1,), device=x1.device, dtype=x1.dtype)
    x_t = (1.0 - t) * x0 + t * x1
    target_v = x1 - x0
    pred_v = model(x_t, t)
    loss = ((pred_v - target_v) ** 2).mean()
    x1_hat = x_t + (1.0 - t) * pred_v
    return loss, x_t, x1_hat
