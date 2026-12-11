"""Section 2.2 Structured NN Layers: Projection and Equality Completion layers."""

from __future__ import annotations

import torch
import torch.nn as nn

from ..constraints.base import ConstraintSet, SupportsProjection, require_oracle
from ..functional.completion import linear_equality_complete
from ..spec import BackwardMode, EnforcerOutput, GuaranteeSpec


class DifferentiableProjectionLayer(nn.Module):
    """Section 2.2.1 / 2.2.3: Forward projection onto K with explicit backward_mode."""

    def __init__(
        self,
        constraint: ConstraintSet,
        backward_mode: BackwardMode = "exact_autodiff",
    ) -> None:
        super().__init__()
        require_oracle(constraint, SupportsProjection, type(self).__name__)
        if backward_mode not in ("exact_autodiff", "straight_through"):
            raise ValueError(f"Unsupported backward_mode: {backward_mode}")
        self.constraint = constraint
        self.backward_mode = backward_mode
        self.spec = GuaranteeSpec(
            name=f"Differentiable Projection ({backward_mode})",
            family="2.2.1",
            guarantee_basis="by_construction",
            backward_mode=backward_mode,
            required_oracles=("project",),
            scope_assumptions=f"Closed-form exact projection for {type(constraint).__name__}.",
        )

    def forward(self, u: torch.Tensor, x: torch.Tensor | None = None) -> EnforcerOutput:
        y_proj = self.constraint.project(u, x)  # type: ignore[attr-defined]
        if self.backward_mode == "straight_through":
            # Form the zero-valued identity-gradient term before adding the projection.
            y = y_proj.detach() + (u - u.detach())
        else:
            y = y_proj
        return EnforcerOutput(y=y, repaired=True, iters=1, converged=True)


class EqualityCompletionLayer(nn.Module):
    """Section 2.2.2: Predict free variables u and solve A_free u + A_dep v = b for v."""

    def __init__(self, A_free: torch.Tensor, A_dep: torch.Tensor, b: torch.Tensor) -> None:
        super().__init__()
        self.register_buffer("A_free", torch.as_tensor(A_free, dtype=torch.float64))
        self.register_buffer("A_dep", torch.as_tensor(A_dep, dtype=torch.float64))
        self.register_buffer("b", torch.as_tensor(b, dtype=torch.float64))
        self.spec = GuaranteeSpec(
            name="Linear Equality Completion Layer",
            family="2.2.2",
            guarantee_basis="by_construction",
            backward_mode="exact_autodiff",
            required_oracles=("linear_equality",),
            scope_assumptions="Nonsingular dependent block A_dep; enforces linear equalities only.",
        )

    def forward(self, u_free: torch.Tensor, x: torch.Tensor | None = None) -> EnforcerOutput:
        y = linear_equality_complete(u_free, self.A_free, self.A_dep, self.b)
        return EnforcerOutput(y=y, repaired=False, iters=1, converged=True)


class UnrolledRepairLayer(nn.Module):
    """Section 2.2.3: Unrolled gradient-based feasibility repair layer (DC3/ENFORCE style).

    Runs a fixed budget of differentiable gradient-descent steps on 0.5 * residual(y)^2,
    unrolling gradients through the executed iterations during training.
    """

    def __init__(
        self,
        constraint: ConstraintSet,
        steps: int = 8,
        step_size: float = 0.8,
        tol: float = 1e-6,
    ) -> None:
        super().__init__()
        self.constraint = constraint
        self.steps = int(steps)
        self.step_size = float(step_size)
        self.tol = float(tol)
        self.spec = GuaranteeSpec(
            name="Unrolled Gradient Repair Layer",
            family="2.2.3",
            guarantee_basis="solver_tolerance",
            backward_mode="unrolled",
            required_oracles=("residual",),
            scope_assumptions=(
                f"Returns after {self.steps} residual descent steps even if the check fails. "
                "The output is feasible to tolerance only when its returned residual passes."
            ),
        )

    def forward(self, u: torch.Tensor, x: torch.Tensor | None = None) -> EnforcerOutput:
        # Enable autograd locally so inference calls inside torch.no_grad() can still compute d(res)/dy
        create_graph = torch.is_grad_enabled() and u.requires_grad
        y = u if create_graph else u.detach()
        for _ in range(self.steps):
            with torch.enable_grad():
                y_in = y if y.requires_grad else y.detach().requires_grad_(True)
                res = self.constraint.residual(y_in, x)
                energy = 0.5 * (res * res).sum()
                (grad,) = torch.autograd.grad(energy, y_in, create_graph=create_graph)
            if create_graph:
                y = y_in - self.step_size * grad
            else:
                y = (y_in - self.step_size * grad).detach()
        converged = bool((self.constraint.residual(y.detach(), x) <= self.tol).all())
        return EnforcerOutput(y=y, repaired=True, iters=self.steps, converged=converged)
