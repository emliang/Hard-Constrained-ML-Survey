"""Section 3.3.3 Constraint Parameterization for Generation (unconstrained latent -> K)."""

from __future__ import annotations

from collections.abc import Callable

import torch

from ..constraints.toy2d import Annulus
from ..constraints.base import SupportsBoundaryRay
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


class AnnulusPolarMap:
    """Polar decoder from R^2 into the annulus; not a global bijection.

    Encodes x = (r cos theta, r sin theta) -> z = (logit((r - r_in)/(r_out - r_in)), theta)
    (with a clamped radial fraction). The decoder is periodic in theta and returns
    feasible radii in [r_in, r_out], up to floating-point error.
    """

    def __init__(self, annulus: Annulus, eps: float = 1e-4) -> None:
        if annulus.dim != 2:
            raise ValueError("AnnulusPolarMap is defined for 2D Annulus.")
        self.annulus = annulus
        self.eps = float(eps)

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        r = torch.linalg.norm(x, dim=-1)
        frac = (r - self.annulus.r_inner) / (self.annulus.r_outer - self.annulus.r_inner)
        frac = torch.clamp(frac, min=self.eps, max=1.0 - self.eps)
        u_r = torch.logit(frac)
        theta = torch.atan2(x[..., 1], x[..., 0])
        return torch.stack([u_r, theta], dim=-1)

    def decode(self, z: torch.Tensor) -> torch.Tensor:
        u_r = z[..., 0]
        theta = z[..., 1]
        r = self.annulus.r_inner + (self.annulus.r_outer - self.annulus.r_inner) * torch.sigmoid(u_r)
        return torch.stack([r * torch.cos(theta), r * torch.sin(theta)], dim=-1)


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
