"""Section 3.3.3 Constraint Parameterization for Generation (unconstrained latent -> K)."""

from __future__ import annotations

from collections.abc import Callable

import torch

from ..constraints.base import SupportsBoundaryRay
from ..constraints.polar import AnnulusPolarMap as AnnulusPolarMap
from ..functional.gauge import gauge_map, inverse_gauge_map, squash_to_ball
from ..spec import GuaranteeSpec
from ._validation import validate_steps


class InteriorGaugeMap:
    """Unconstrained latent coordinates for the interior of a bounded radial domain."""

    def __init__(self, constraint: SupportsBoundaryRay) -> None:
        self.constraint = constraint

    def encode(self, y: torch.Tensor) -> torch.Tensor:
        ball = inverse_gauge_map(y, self.constraint.interior_point(ref=y),
                                 self.constraint.boundary_distance, eps=0.)
        radius = torch.linalg.vector_norm(ball, dim=-1, keepdim=True)
        # A finite inverse does not exist at the boundary; never clip training data.
        if not (torch.isfinite(y).all() and torch.all(radius < 1 - 8 * torch.finfo(y.dtype).eps)):
            raise ValueError("Gauge encoding requires strictly interior targets, separated from the boundary at working precision.")
        denom = torch.where(radius > 0, radius, torch.ones_like(radius))
        return ball * torch.where(radius > 0, radius.atanh() / denom, torch.ones_like(radius))

    def decode(self, z: torch.Tensor) -> torch.Tensor:
        return gauge_map(squash_to_ball(z), self.constraint.interior_point(ref=z),
                         self.constraint.boundary_distance, eps=0.)


class ReparamFlowSampler:
    """Section 3.3.3: Integrate flow in unconstrained latent coordinates and decode into K."""

    def __init__(self, decode_fn: Callable[[torch.Tensor], torch.Tensor], steps: int = 40, scope: str = "") -> None:
        self.decode_fn = decode_fn
        self.steps = validate_steps(steps)
        self.spec = GuaranteeSpec(
            name="Parameterization Flow Sampling",
            family="3.3.3",
            guarantee_basis="by_construction",
            required_oracles=("decode_map",),
            scope_assumptions=scope or (
                "The supplied decoder must map the latent space into K. "
                "This guarantees the decoded output's feasibility, not its law."
            ),
        )

    @torch.no_grad()
    def sample(
        self,
        drift_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
        z0: torch.Tensor,
    ) -> tuple[torch.Tensor, int]:
        z = z0.clone()
        dt = 1.0 / self.steps
        for k in range(self.steps):
            t = torch.full(z.shape[:-1] + (1,), k * dt, dtype=z.dtype, device=z.device)
            z = z + dt * drift_fn(z, t)
        return self.decode_fn(z), 1
