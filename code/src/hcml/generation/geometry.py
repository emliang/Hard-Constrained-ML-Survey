"""Section 3.3.2.1 Geometry-Aware Sampling: Reflected Flow Sampler."""

from __future__ import annotations

from collections.abc import Callable

import torch

from ..constraints.base import ConstraintSet, SupportsReflection, require_oracle
from ..spec import GuaranteeSpec


class ReflectedFlowSampler:
    """Section 3.3.2.1: Euler flow integration with exact boundary reflection at every step."""

    def __init__(self, constraint: ConstraintSet, steps: int = 40) -> None:
        require_oracle(constraint, SupportsReflection, type(self).__name__)
        self.constraint = constraint
        self.steps = int(steps)
        self.spec = GuaranteeSpec(
            name="Reflected Flow Sampling",
            family="3.3.2.1",
            guarantee_basis="by_construction",
            required_oracles=("reflect",),
            scope_assumptions=f"Closed domain {type(constraint).__name__} with exact reflection operator at each discrete step.",
        )

    @torch.no_grad()
    def sample(
        self,
        drift_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
        x0: torch.Tensor,
    ) -> tuple[torch.Tensor, int]:
        x = self.constraint.reflect(x0)  # type: ignore[attr-defined]
        dt = 1.0 / self.steps
        for k in range(self.steps):
            t = torch.full(x.shape[:-1] + (1,), k * dt, dtype=x.dtype, device=x.device)
            x = x + dt * drift_fn(x, t)
            x = self.constraint.reflect(x)  # type: ignore[attr-defined]
        return x, self.steps + 1
