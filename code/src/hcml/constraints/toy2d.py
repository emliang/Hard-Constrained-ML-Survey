"""Canonical 2D survey benchmark sets matching Figures 1 and 2 of the portal."""

from __future__ import annotations

import math

import torch

from ..functional.projection import project_ball, project_budget_simplex
from .base import ConstraintSet


class BudgetSimplex(ConstraintSet):
    """2D (or d-D) budget simplex {y >= 0 : sum(y) <= budget}."""

    def __init__(self, dim: int = 2, budget: float = 1.0) -> None:
        if dim < 2 or budget <= 0:
            raise ValueError("BudgetSimplex requires dim >= 2 and budget > 0.")
        self.dim = dim
        self.budget = float(budget)

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        neg = torch.relu(-y).max(dim=-1).values
        over = torch.relu(y.sum(dim=-1) - self.budget)
        return torch.maximum(neg, over)

    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        return project_budget_simplex(y, budget=self.budget)

    def interior_point(self, x: torch.Tensor | None = None, *, ref: torch.Tensor | None = None) -> torch.Tensor:
        val = self.budget / (self.dim + 1.0)
        if ref is not None:
            return torch.full((self.dim,), val, dtype=ref.dtype, device=ref.device)
        return torch.full((self.dim,), val, dtype=torch.float32)

    def boundary_distance(self, u: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        c = self.interior_point(ref=u)
        eps = 1e-12
        big = 1e9
        # Hit y_i = 0 when u_i < 0: t_i = -c_i / u_i (use finite sentinel for NaN-safe backward)
        t_neg = torch.where(u < -eps, -c / u.clamp_max(-eps), torch.full_like(u, big))
        t_min_coord = t_neg.min(dim=-1).values
        # Hit sum(y) = budget when sum(u) > 0: t_sum = (budget - sum(c)) / sum(u)
        u_sum = u.sum(dim=-1)
        slack = self.budget - c.sum()
        t_sum = torch.where(u_sum > eps, slack / u_sum.clamp_min(eps), torch.full_like(u_sum, big))
        return torch.minimum(t_min_coord, t_sum)


class ClippedDisk(ConstraintSet):
    """Figure 1 feasible set: disk ||y||_2 <= radius intersected with halfspace n^T y <= offset.

    Supports exact closed-form Euclidean projection and exact radial boundary distance
    from the interior origin x_0 = 0 (requires 0 < offset < radius).
    """

    def __init__(
        self,
        radius: float = 1.0,
        offset: float = 0.55,
        normal: tuple[float, float] = (1.0, 1.0),
    ) -> None:
        if not (0.0 < offset < radius):
            raise ValueError("ClippedDisk requires 0 < offset < radius so origin is strictly interior.")
        self.dim = 2
        self.radius = float(radius)
        self.offset = float(offset)
        n = torch.tensor(normal, dtype=torch.float32)
        n = n / torch.linalg.norm(n)
        self._normal = n
        # Unit tangent orthogonal to normal in R^2
        self._tangent = torch.tensor([-n[1].item(), n[0].item()], dtype=torch.float32)
        self._half_chord = math.sqrt(self.radius * self.radius - self.offset * self.offset)

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        n = self._normal.to(dtype=y.dtype, device=y.device)
        v_disk = torch.relu(torch.linalg.norm(y, dim=-1) - self.radius)
        v_half = torch.relu((y * n).sum(dim=-1) - self.offset)
        return torch.maximum(v_disk, v_half)

    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        """Exact closed-form Euclidean projection onto B(0, r) cap {n^T y <= offset}."""
        n = self._normal.to(dtype=y.dtype, device=y.device)
        w = self._tangent.to(dtype=y.dtype, device=y.device)

        # Case 1: disk projection already satisfies halfspace
        y_disk = project_ball(y, self.radius)
        ok_disk = (y_disk * n).sum(dim=-1, keepdim=True) <= self.offset

        # Case 2: project onto halfspace boundary line n^T y = offset, then clamp along chord
        t_tan = (y * w).sum(dim=-1, keepdim=True)
        t_clamped = torch.clamp(t_tan, min=-self._half_chord, max=self._half_chord)
        y_chord = self.offset * n + t_clamped * w

        return torch.where(ok_disk, y_disk, y_chord)

    def interior_point(self, x: torch.Tensor | None = None, *, ref: torch.Tensor | None = None) -> torch.Tensor:
        if ref is not None:
            return torch.zeros(2, dtype=ref.dtype, device=ref.device)
        return torch.zeros(2, dtype=torch.float32)

    def boundary_distance(self, u: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        n = self._normal.to(dtype=u.dtype, device=u.device)
        dot = (u * n).sum(dim=-1)
        eps = 1e-12
        r_half = torch.where(dot > eps, self.offset / dot.clamp_min(eps), torch.full_like(dot, 1e9))
        r_disk = torch.full_like(dot, self.radius)
        return torch.minimum(r_disk, r_half)


class Annulus(ConstraintSet):
    """Figure 2 nonconvex feasible set: {x in R^d : r_inner <= ||x||_2 <= r_outer}."""

    def __init__(self, dim: int = 2, r_inner: float = 1.0, r_outer: float = 2.0) -> None:
        if not (0.0 < r_inner < r_outer):
            raise ValueError("Annulus requires 0 < r_inner < r_outer.")
        self.dim = dim
        self.r_inner = float(r_inner)
        self.r_outer = float(r_outer)

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        r = torch.linalg.norm(y, dim=-1)
        return torch.maximum(torch.relu(self.r_inner - r), torch.relu(r - self.r_outer))

    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        """Exact Euclidean projection onto the closed annulus (breaks zero-norm symmetry along e_1)."""
        eps = 1e-12
        r = torch.linalg.norm(y, dim=-1, keepdim=True)
        e1 = torch.zeros_like(y)
        e1[..., 0] = 1.0
        unit = torch.where(r > eps, y / r.clamp_min(eps), e1)
        r_clamped = torch.clamp(r, min=self.r_inner, max=self.r_outer)
        return unit * r_clamped

    def reflect(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        """Radial mirror reflection into [r_inner, r_outer] along the current ray."""
        eps = 1e-12
        r = torch.linalg.norm(y, dim=-1, keepdim=True)
        e1 = torch.zeros_like(y)
        e1[..., 0] = 1.0
        unit = torch.where(r > eps, y / r.clamp_min(eps), e1)
        width = self.r_outer - self.r_inner
        period = 2.0 * width
        shifted = torch.remainder(r - self.r_inner, period)
        r_ref = self.r_inner + torch.where(shifted <= width, shifted, period - shifted)
        return unit * r_ref
