"""Section 2.4 Post-Processing Approaches: Euclidean Projection & Radial Gauge Repair."""

from __future__ import annotations

import torch
import torch.nn as nn

from ..constraints.base import (
    ConstraintSet,
    SupportsBoundaryRay,
    SupportsProjection,
    require_oracle,
)
from ..functional.gauge import _safe_norm_and_unit
from ..spec import EnforcerOutput, GuaranteeSpec


class PostHocProjection(nn.Module):
    """Section 2.4.2: Inference-time projection repair without training through the projection."""

    def __init__(self, constraint: ConstraintSet) -> None:
        super().__init__()
        require_oracle(constraint, SupportsProjection, type(self).__name__)
        self.constraint = constraint
        self.spec = GuaranteeSpec(
            name="Post-Hoc Projection",
            family="2.4.2",
            guarantee_basis="by_construction",
            backward_mode="none_posthoc",
            required_oracles=("project",),
            scope_assumptions=f"Inference-only Euclidean projection onto {type(constraint).__name__}; predictor trained unconstrained.",
        )

    @torch.no_grad()
    def forward(self, u: torch.Tensor, x: torch.Tensor | None = None) -> EnforcerOutput:
        y = self.constraint.project(u.detach(), x)  # type: ignore[attr-defined]
        return EnforcerOutput(y=y, repaired=True, iters=1, converged=True)


class RadialRepairPostProcess(nn.Module):
    """Section 2.4.3: Projection-analogous radial/gauge correction along ray from interior point.

    Leaves feasible points untouched; rescales infeasible points along the ray from x_0 to the
    exact boundary point without solving a Euclidean projection QP.
    """

    def __init__(self, constraint: ConstraintSet) -> None:
        super().__init__()
        require_oracle(constraint, SupportsBoundaryRay, type(self).__name__)
        self.constraint = constraint
        self.spec = GuaranteeSpec(
            name="Radial Gauge Repair",
            family="2.4.3",
            guarantee_basis="by_construction",
            backward_mode="none_posthoc",
            required_oracles=("interior_point", "boundary_distance"),
            scope_assumptions=f"Star-shaped / convex {type(constraint).__name__} with known interior point; non-orthogonal repair.",
        )

    @torch.no_grad()
    def forward(self, u: torch.Tensor, x: torch.Tensor | None = None) -> EnforcerOutput:
        u_det = u.detach()
        center = self.constraint.interior_point(x, ref=u_det)  # type: ignore[attr-defined]
        delta = u_det - center
        dist, unit, nonzero = _safe_norm_and_unit(delta)
        R = self.constraint.boundary_distance(unit, x)  # type: ignore[attr-defined]
        if R.ndim == u_det.ndim - 1:
            R = R.unsqueeze(-1)
        scale = torch.clamp(R / dist.clamp_min(1e-12), max=1.0)
        y = torch.where(nonzero, center + delta * scale, center.expand_as(u_det))
        return EnforcerOutput(y=y, repaired=True, iters=1, converged=True)
