"""General-purpose reusable constraint sets (Box, Ball, Simplex, Halfspace, AffineEquality)."""

from __future__ import annotations

import torch

from ..functional.projection import (
    project_affine_eq,
    project_ball,
    project_box,
    project_halfspace,
    project_simplex,
)
from .base import ConstraintSet


class BoxConstraint(ConstraintSet):
    """Axis-aligned box {y in R^d : low <= y <= high}."""

    def __init__(self, low: torch.Tensor | list[float], high: torch.Tensor | list[float]) -> None:
        self._low = torch.as_tensor(low, dtype=torch.float64)
        self._high = torch.as_tensor(high, dtype=torch.float64)
        if self._low.shape != self._high.shape or self._low.ndim != 1:
            raise ValueError("low and high must be 1D tensors of matching shape.")
        if bool((self._low >= self._high).any()):
            raise ValueError("BoxConstraint requires low < high strictly in every coordinate.")
        self.dim = int(self._low.shape[0])

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        low = self._low.to(dtype=y.dtype, device=y.device)
        high = self._high.to(dtype=y.dtype, device=y.device)
        v_low = torch.relu(low - y)
        v_high = torch.relu(y - high)
        return torch.maximum(v_low, v_high).max(dim=-1).values

    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        low = self._low.to(dtype=y.dtype, device=y.device)
        high = self._high.to(dtype=y.dtype, device=y.device)
        return project_box(y, low, high)

    def reflect(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        """Exact mirror reflection into [low, high] via triangle wave."""
        low = self._low.to(dtype=y.dtype, device=y.device)
        high = self._high.to(dtype=y.dtype, device=y.device)
        width = high - low
        period = 2.0 * width
        shifted = torch.remainder(y - low, period)
        folded = torch.where(shifted <= width, shifted, period - shifted)
        return low + folded

    def interior_point(self, x: torch.Tensor | None = None, *, ref: torch.Tensor | None = None) -> torch.Tensor:
        c = 0.5 * (self._low + self._high)
        if ref is not None:
            c = c.to(dtype=ref.dtype, device=ref.device)
        return c

    def boundary_distance(self, u: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        low = self._low.to(dtype=u.dtype, device=u.device)
        high = self._high.to(dtype=u.dtype, device=u.device)
        half = 0.5 * (high - low)
        # Distance from midpoint along unit direction u: min_i half_i / |u_i|
        eps = 1e-12
        t = half / u.abs().clamp_min(eps)
        return t.min(dim=-1).values


class BallConstraint(ConstraintSet):
    """Closed L2 ball {y in R^d : ||y - center||_2 <= radius}."""

    def __init__(self, dim: int, radius: float = 1.0, center: list[float] | torch.Tensor | None = None) -> None:
        if radius <= 0:
            raise ValueError("radius must be strictly positive.")
        self.dim = dim
        self.radius = float(radius)
        self._center = (
            torch.zeros(dim, dtype=torch.float64)
            if center is None else torch.as_tensor(center, dtype=torch.float64)
        )

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        c = self._center.to(dtype=y.dtype, device=y.device)
        return torch.relu(torch.linalg.norm(y - c, dim=-1) - self.radius)

    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        c = self._center.to(dtype=y.dtype, device=y.device)
        return project_ball(y, self.radius, c)

    def reflect(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        c = self._center.to(dtype=y.dtype, device=y.device)
        delta = y - c
        r = torch.linalg.norm(delta, dim=-1, keepdim=True)
        # Fold r into [0, radius] via mirror reflection across radius
        period = 2.0 * self.radius
        rem = torch.remainder(r, period)
        r_ref = torch.where(rem <= self.radius, rem, period - rem)
        scale = torch.where(r > 1e-12, r_ref / r.clamp_min(1e-12), torch.ones_like(r))
        return c + delta * scale

    def interior_point(self, x: torch.Tensor | None = None, *, ref: torch.Tensor | None = None) -> torch.Tensor:
        c = self._center
        if ref is not None:
            c = c.to(dtype=ref.dtype, device=ref.device)
        return c

    def boundary_distance(self, u: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        return torch.full(u.shape[:-1], self.radius, dtype=u.dtype, device=u.device)


class SimplexConstraint(ConstraintSet):
    """Probability simplex {y in R^d : y >= 0, sum(y) = total}."""

    def __init__(self, dim: int, total: float = 1.0) -> None:
        if dim < 2 or total <= 0:
            raise ValueError("SimplexConstraint requires dim >= 2 and total > 0.")
        self.dim = dim
        self.total = float(total)

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        neg = torch.relu(-y).max(dim=-1).values
        eq = (y.sum(dim=-1) - self.total).abs()
        return torch.maximum(neg, eq)

    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        return project_simplex(y, total=self.total)


class HalfspaceConstraint(ConstraintSet):
    """Closed halfspace {y in R^d : normal^T y <= rhs}."""

    def __init__(self, normal: list[float] | torch.Tensor, rhs: float) -> None:
        n = torch.as_tensor(normal, dtype=torch.float64)
        norm = torch.linalg.norm(n)
        if float(norm) <= 1e-12:
            raise ValueError("normal must be nonzero.")
        self._normal = n / norm
        self.rhs = float(rhs) / float(norm)
        self.dim = int(n.shape[0])

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        n = self._normal.to(dtype=y.dtype, device=y.device)
        return torch.relu((y * n).sum(dim=-1) - self.rhs)

    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        return project_halfspace(y, self._normal, self.rhs)


class AffineEqualityConstraint(ConstraintSet):
    """Linear equality subspace {y in R^n : A y = b}."""

    def __init__(self, A: torch.Tensor, b: torch.Tensor, *, tol: float = 1e-6) -> None:
        self._A = torch.as_tensor(A)
        self._b = torch.as_tensor(b)
        if self._A.ndim != 2 or self._b.ndim != 1 or self._A.shape[0] != self._b.shape[0]:
            raise ValueError("Expected A of shape (m, n) and b of shape (m,).")
        self.dim = int(self._A.shape[1])
        self.tol = tol

    @property
    def A(self) -> torch.Tensor:
        return self._A

    @property
    def b(self) -> torch.Tensor:
        return self._b

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        y_work = y.to(torch.float64)
        A = self._A.to(y_work)
        b = self._b.to(y_work)
        res = (torch.matmul(y_work, A.transpose(-1, -2)) - b).abs()
        return res.max(dim=-1).values.to(y.dtype)

    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        return project_affine_eq(y, self._A, self._b, tol=self.tol)
