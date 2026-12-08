"""Stateless linear equality completion (Section 2.2.2)."""

from __future__ import annotations

import torch


def linear_equality_complete(
    u_free: torch.Tensor,
    A_free: torch.Tensor,
    A_dep: torch.Tensor,
    b: torch.Tensor,
) -> torch.Tensor:
    """Reconstruct dependent variables v from A_free u + A_dep v = b and return [u, v].

    Args:
        u_free: (*batch, n_free)
        A_free: (m, n_free)
        A_dep:  (m, m) nonsingular square matrix
        b:      (m,)
    """
    A_f = A_free.to(dtype=u_free.dtype, device=u_free.device)
    A_d = A_dep.to(dtype=u_free.dtype, device=u_free.device)
    b_t = b.to(dtype=u_free.dtype, device=u_free.device)
    rhs = b_t - torch.matmul(u_free, A_f.transpose(-1, -2))
    # Solve A_d @ v^T = rhs^T -> v = solve(A_d, rhs.unsqueeze(-1)).squeeze(-1)
    v_dep = torch.linalg.solve(A_d, rhs.unsqueeze(-1)).squeeze(-1)
    return torch.cat([u_free, v_dep], dim=-1)
