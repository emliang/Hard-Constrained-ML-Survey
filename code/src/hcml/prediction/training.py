"""Section 2.1 Training-Based Approaches: Soft-Penalty and Primal-Dual Lagrangian."""

from __future__ import annotations

import torch
import torch.nn as nn

from ..constraints.base import ConstraintSet
from ..spec import GuaranteeSpec


class SoftPenaltyLoss(nn.Module):
    """Section 2.1.1: L_task + weight * mean(residual(y)^p)."""

    SPEC = GuaranteeSpec(
        name="Soft-Penalty Training",
        family="2.1.1",
        guarantee_basis="empirical",
        backward_mode="exact_autodiff",
        required_oracles=("residual",),
        scope_assumptions="Differentiable violation measure; no deployment-time feasibility guarantee.",
    )

    def __init__(self, weight: float = 10.0, power: float = 2.0) -> None:
        super().__init__()
        self.weight = float(weight)
        self.power = float(power)

    def forward(
        self,
        y_pred: torch.Tensor,
        task_loss: torch.Tensor,
        constraint: ConstraintSet,
        x: torch.Tensor | None = None,
    ) -> torch.Tensor:
        res = constraint.residual(y_pred, x)
        pen = (res ** self.power).mean()
        return task_loss + self.weight * pen


class PrimalDualLoss(nn.Module):
    """Section 2.1.2: Augmented-Lagrangian primal-dual training with dual ascent step."""

    SPEC = GuaranteeSpec(
        name="Primal-Dual Lagrangian Training",
        family="2.1.2",
        guarantee_basis="empirical",
        backward_mode="exact_autodiff",
        required_oracles=("residual",),
        scope_assumptions="Expectation-level dual update; finite training does not certify pointwise feasibility.",
    )

    def __init__(self, dual_lr: float = 0.5, rho: float = 5.0, init_lambda: float = 1.0) -> None:
        super().__init__()
        self.dual_lr = float(dual_lr)
        self.rho = float(rho)
        self.register_buffer("lam", torch.tensor(float(init_lambda), dtype=torch.float64))

    def forward(
        self,
        y_pred: torch.Tensor,
        task_loss: torch.Tensor,
        constraint: ConstraintSet,
        x: torch.Tensor | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        res = constraint.residual(y_pred, x)
        mean_res = res.mean()
        loss = task_loss + self.lam.to(mean_res) * mean_res + 0.5 * self.rho * (res * res).mean()
        return loss, mean_res.detach()

    @torch.no_grad()
    def step_dual(self, mean_violation: torch.Tensor | float) -> None:
        val = float(mean_violation)
        self.lam.add_(self.dual_lr * val).clamp_(min=0.0, max=1e4)
