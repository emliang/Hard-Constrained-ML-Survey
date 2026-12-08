"""Section 2.3 Constraint Parameterization: Feasible Combinations & Global Gauge Maps."""

from __future__ import annotations

import torch
import torch.nn as nn

from ..constraints.base import ConstraintSet, SupportsBoundaryRay, require_oracle
from ..functional.gauge import gauge_map, squash_to_ball
from ..spec import EnforcerOutput, GuaranteeSpec


class GaugeParameterization(nn.Module):
    """Section 2.3.3: Squash unconstrained logits to unit ball B and decode via radial gauge map."""

    def __init__(self, constraint: ConstraintSet) -> None:
        super().__init__()
        require_oracle(constraint, SupportsBoundaryRay, type(self).__name__)
        self.constraint = constraint
        self.spec = GuaranteeSpec(
            name="Gauge Feasible-Set Parameterization",
            family="2.3.3",
            guarantee_basis="by_construction",
            backward_mode="exact_autodiff",
            required_oracles=("interior_point", "boundary_distance"),
            scope_assumptions=f"Star-shaped / convex compact {type(constraint).__name__} with known interior point.",
        )

    def forward(self, u: torch.Tensor, x: torch.Tensor | None = None) -> EnforcerOutput:
        z = squash_to_ball(u)
        center = self.constraint.interior_point(x, ref=u)  # type: ignore[attr-defined]
        y = gauge_map(z, center, lambda dirs: self.constraint.boundary_distance(dirs, x))  # type: ignore[attr-defined]
        return EnforcerOutput(y=y, repaired=False, iters=1, converged=True)


class ConvexCombinationLayer(nn.Module):
    """Section 2.3.1: Output convex combinations of fixed feasible vertices."""

    def __init__(self, vertices: torch.Tensor) -> None:
        super().__init__()
        verts = torch.as_tensor(vertices, dtype=torch.float32)
        if verts.ndim != 2:
            raise ValueError("vertices must have shape (num_vertices, dim).")
        self.register_buffer("vertices", verts)
        self.spec = GuaranteeSpec(
            name="Convex Combination Parameterization",
            family="2.3.1",
            guarantee_basis="by_construction",
            backward_mode="exact_autodiff",
            required_oracles=("feasible_vertices",),
            scope_assumptions="Output lies in conv(vertices); requires conv(vertices) subset K.",
        )

    def forward(self, logits: torch.Tensor, x: torch.Tensor | None = None) -> EnforcerOutput:
        weights = torch.softmax(logits, dim=-1)
        verts = self.vertices.to(dtype=logits.dtype, device=logits.device)
        y = torch.matmul(weights, verts)
        return EnforcerOutput(y=y, repaired=False, iters=1, converged=True)
