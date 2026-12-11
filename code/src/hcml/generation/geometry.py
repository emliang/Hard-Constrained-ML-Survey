"""Section 3.3.2.1 Geometry-Aware Sampling: Reflected Flow Sampler."""

from __future__ import annotations

from collections.abc import Callable

import torch

from ..constraints.base import ConstraintSet, SupportsReflection, require_oracle
from ..spec import GuaranteeSpec
from ._validation import validate_steps


class ReflectedFlowSampler:
    """Section 3.3.2.1: Euler proposals folded back into the domain by a reflection oracle."""

    def __init__(self, constraint: ConstraintSet, steps: int = 40) -> None:
        require_oracle(constraint, SupportsReflection, type(self).__name__)
        self.constraint = constraint
        self.steps = validate_steps(steps)
        self.spec = GuaranteeSpec(
            name="Reflected Flow Sampling",
            family="3.3.2.1",
            guarantee_basis="by_construction",
            required_oracles=("reflect",),
            scope_assumptions=(
                f"The {type(constraint).__name__} reflection oracle must map into the domain. "
                "This enforces the reflected initial state and discrete iterates, "
                "not the segments between them or an exact reflected-process law."
            ),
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
