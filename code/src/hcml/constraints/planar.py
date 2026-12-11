"""Centered planar convex sets defined by a rotated ellipse and halfspaces."""

from __future__ import annotations

import math

import torch

from .base import ConstraintSet


class PlanarConvexSet(ConstraintSet):
    """An ellipse, a bounded polygon, or their intersection, with interior origin.

    Projection is a batched, forward-only numerical oracle, not a differentiable layer.
    """

    dim = 2

    def __init__(self, semiaxes=None, angle=0.0, normals=(), offsets=()) -> None:
        a = torch.as_tensor(normals, dtype=torch.float64)
        if a.numel() == 0 and a.ndim == 1:
            a = a.reshape(0, 2)
        b = torch.as_tensor(offsets, dtype=torch.float64)
        if a.ndim != 2 or a.shape[1] != 2 or b.shape != (len(a),):
            raise ValueError("Provide one 2D normal per halfspace offset.")
        norms = torch.linalg.vector_norm(a, dim=-1)
        if not (torch.isfinite(a).all() and torch.isfinite(b).all() and (norms > 0).all() and (b > 0).all()):
            raise ValueError("Halfspaces must have finite nonzero normals and positive offsets.")
        self._a, self._b = a / norms[:, None], b / norms
        self._axes = None if semiaxes is None else torch.as_tensor(semiaxes, dtype=torch.float64)
        self._angle = float(angle)
        if not math.isfinite(self._angle):
            raise ValueError("Ellipse angle must be finite.")
        c, s = math.cos(self._angle), math.sin(self._angle)
        self._rotation = torch.tensor([[c, -s], [s, c]], dtype=torch.float64)
        if self._axes is not None:
            if self._axes.shape != (2,) or not (torch.isfinite(self._axes).all() and (self._axes > 0).all()):
                raise ValueError("Ellipse semiaxes must be finite and positive.")
        else:
            # Boundedness requires the normals to positively span the plane.
            angles = sorted(math.atan2(y, x) for x, y in self._a.tolist())
            if len(angles) < 3 or max(
                right - left for left, right in zip(angles, angles[1:] + [angles[0] + 2 * math.pi])
            ) >= math.pi:
                raise ValueError("A polygon without an ellipse must be bounded.")
        self._base, self._tangent, self._interval = self._edge_intervals()

    def _edge_intervals(self):
        base, tangent, intervals = [], [], []
        for n, b in zip(self._a, self._b):
            p = b * n
            u = torch.stack((-n[1], n[0]))
            low, high = -math.inf, math.inf
            if self._axes is not None:
                v, w = (p @ self._rotation) / self._axes, (u @ self._rotation) / self._axes
                vv, vw, ww = v.dot(v).item(), v.dot(w).item(), w.dot(w).item()
                disc = vw * vw - ww * (vv - 1)
                if disc < -1e-14:
                    continue
                delta = math.sqrt(max(0, disc))
                low, high = (-vw - delta) / ww, (-vw + delta) / ww
            for slope, slack in zip((self._a @ u).tolist(), (self._b - self._a @ p).tolist()):
                if slope > 1e-14:
                    high = min(high, slack / slope)
                elif slope < -1e-14:
                    low = max(low, slack / slope)
                elif slack < -1e-14:
                    low, high = math.inf, -math.inf
            if low <= high:
                base.append(p)
                tangent.append(u)
                intervals.append((low, high))
        empty = torch.empty((0, 2), dtype=torch.float64)
        if not base:
            return empty, empty, empty
        return torch.stack(base), torch.stack(tangent), torch.tensor(intervals, dtype=torch.float64)

    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        residual = y.new_zeros(y.shape[:-1])
        if self._axes is not None:
            axes = self._axes.to(y)
            norm = torch.linalg.vector_norm((y @ self._rotation.to(y)) / axes, dim=-1)
            residual = (norm - 1).relu() * axes.min()
        if self._a.numel():
            residual = torch.maximum(residual, (y @ self._a.to(y).T - self._b.to(y)).amax(dim=-1).relu())
        return residual

    def interior_point(self, x: torch.Tensor | None = None, *, ref: torch.Tensor | None = None) -> torch.Tensor:
        return ref.new_zeros(2) if ref is not None else torch.zeros(2, dtype=torch.float64)

    def boundary_distance(self, u: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        eps = torch.finfo(u.dtype).eps
        radius = u.new_full(u.shape[:-1], math.inf)
        if self._axes is not None:
            radius = torch.linalg.vector_norm((u @ self._rotation.to(u)) / self._axes.to(u), dim=-1)
            radius = radius.clamp_min(eps).reciprocal()
        if self._a.numel():
            denom = u @ self._a.to(u).T
            hit = torch.where(denom > eps, self._b.to(u) / denom.clamp_min(eps), math.inf)
            radius = torch.minimum(radius, hit.amin(dim=-1))
        return radius

    @torch.no_grad()
    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        inside = self.residual(y) == 0
        if inside.all():
            return y.clone()
        candidates, costs = [], []
        if self._axes is not None:
            axes, rotation = self._axes.to(y), self._rotation.to(y)
            z = y @ rotation
            axes_sq = axes.square()
            lo = y.new_zeros((*y.shape[:-1], 1))
            hi = torch.linalg.vector_norm(axes * z, dim=-1, keepdim=True)
            # The upper bracket is on the feasible side of the ellipse equation.
            for _ in range(48):
                mid = (lo + hi) * 0.5
                outside = ((axes * z / (axes_sq + mid)).square().sum(dim=-1, keepdim=True) > 1)
                lo = torch.where(outside, mid, lo)
                hi = torch.where(outside, hi, mid)
            q = (z * (axes_sq / (axes_sq + hi))) @ rotation.T
            valid = self.residual(q) <= 16 * torch.finfo(y.dtype).eps * axes.max()
            candidates.append(q.unsqueeze(-2))
            costs.append(torch.where(valid, (q - y).square().sum(dim=-1), math.inf).unsqueeze(-1))
        if self._base.numel():
            base, tangent, bounds = self._base.to(y), self._tangent.to(y), self._interval.to(y)
            along = ((y.unsqueeze(-2) - base) * tangent).sum(dim=-1)
            q = base + along.clamp(min=bounds[:, 0], max=bounds[:, 1]).unsqueeze(-1) * tangent
            candidates.append(q)
            costs.append((q - y.unsqueeze(-2)).square().sum(dim=-1))
        # Any remaining optimum lies on a clipped facet, including its endpoints.
        candidates = torch.cat(candidates, dim=-2)
        index = torch.cat(costs, dim=-1).argmin(dim=-1)
        pick = index.unsqueeze(-1).unsqueeze(-1).expand(*index.shape, 1, 2)
        best = candidates.gather(-2, pick).squeeze(-2)
        return torch.where(inside.unsqueeze(-1), y, best)
