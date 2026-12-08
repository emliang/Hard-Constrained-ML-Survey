"""Section 3.3.1 Training-Based Constrained Generation: endpoint violation penalty."""

from __future__ import annotations

import torch
import torch.nn as nn

from ..constraints.base import ConstraintSet
from ..spec import GuaranteeSpec
from .flow import flow_matching_loss


class PenaltyFlowLoss(nn.Module):
    """Section 3.3.1: Flow-matching loss + constraint penalty on predicted endpoint x1_hat."""

    SPEC = GuaranteeSpec(
        name="Penalty-Regularized Flow Matching",
        family="3.3.1",
        guarantee_basis="empirical",
        backward_mode="exact_autodiff",
        required_oracles=("residual",),
        scope_assumptions="Encourages feasible endpoints during training; no sample-wise deployment guarantee.",
    )

    def __init__(self, penalty_weight: float = 20.0) -> None:
        super().__init__()
        self.penalty_weight = float(penalty_weight)

    def forward(
        self,
        model: nn.Module,
        x1: torch.Tensor,
        x0: torch.Tensor,
        constraint: ConstraintSet,
    ) -> torch.Tensor:
        fm_loss, _, x1_hat = flow_matching_loss(model, x1, x0)
        res = constraint.residual(x1_hat)
        return fm_loss + self.penalty_weight * (res * res).mean()
