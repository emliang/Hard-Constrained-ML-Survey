"""Contract tests for Prediction enforcers: OOD feasibility, boundary gradients, backward modes."""

from __future__ import annotations

import pytest
import torch

from hcml.constraints import AffineEqualityConstraint, BoxConstraint, BudgetSimplex, ClippedDisk
from hcml.prediction import (
    ConvexCombinationLayer,
    DifferentiableProjectionLayer,
    EqualityCompletionLayer,
    GaugeParameterization,
    PostHocProjection,
    PrimalDualLoss,
    RadialRepairPostProcess,
    SoftPenaltyLoss,
    UnrolledRepairLayer,
)


@pytest.mark.parametrize(
    "constraint",
    [ClippedDisk(radius=1.0, offset=0.55), BudgetSimplex(dim=2, budget=1.0)],
    ids=lambda c: type(c).__name__,
)
@pytest.mark.parametrize("mode", ["exact_autodiff", "straight_through"])
def test_differentiable_projection_ood_feasibility_and_grad(constraint, mode):
    layer = DifferentiableProjectionLayer(constraint, backward_mode=mode)
    # Include interior, boundary, origin, and extreme OOD points
    u = torch.tensor(
        [[0.0, 0.0], [0.2, 0.2], [5.0, 5.0], [-10.0, 8.0], [0.55, 0.55], [100.0, -50.0]],
        dtype=torch.float64,
        requires_grad=True,
    )
    out = layer(u)
    assert out.converged
    assert float(constraint.residual(out.y.detach()).max()) <= 1e-5
    loss = (out.y ** 2).sum()
    loss.backward()
    assert u.grad is not None
    assert bool(torch.isfinite(u.grad).all()), "Found NaN/Inf gradient at boundary or OOD point"


def test_straight_through_preserves_projection_even_for_large_inputs():
    constraint = BoxConstraint([1.0], [2.0])
    u = torch.tensor([[2.0**56]], dtype=torch.float64, requires_grad=True)
    layer = DifferentiableProjectionLayer(constraint, backward_mode="straight_through")
    y = layer(u).y
    assert torch.equal(y, constraint.project(u))
    assert bool(constraint.is_feasible(y).all())
    (grad,) = torch.autograd.grad(y.sum(), u)
    assert torch.equal(grad, torch.ones_like(u))


@pytest.mark.parametrize("layer", [PostHocProjection, DifferentiableProjectionLayer])
def test_projection_layers_do_not_report_success_for_inconsistent_equalities(layer):
    A = torch.ones((2, 1), dtype=torch.float64)
    b = torch.tensor([0.0, 1.0], dtype=torch.float64)
    with pytest.raises(ValueError, match="Affine projection residual.*exceeds tolerance"):
        layer(AffineEqualityConstraint(A, b))(torch.zeros((1, 1), dtype=torch.float64))


@pytest.mark.parametrize(
    "constraint",
    [ClippedDisk(radius=1.0, offset=0.55), BudgetSimplex(dim=2, budget=1.0)],
    ids=lambda c: type(c).__name__,
)
def test_gauge_parameterization_ood_feasibility_and_grad(constraint):
    layer = GaugeParameterization(constraint)
    u = torch.tensor(
        [[0.0, 0.0], [0.1, -0.2], [10.0, 10.0], [-50.0, 20.0]],
        dtype=torch.float64,
        requires_grad=True,
    )
    out = layer(u)
    assert float(constraint.residual(out.y.detach()).max()) <= 1e-5
    (out.y ** 2).sum().backward()
    assert u.grad is not None
    assert bool(torch.isfinite(u.grad).all())


def test_posthoc_projection_does_not_backpropagate():
    c = ClippedDisk()
    post = PostHocProjection(c)
    u = torch.tensor([[3.0, 4.0]], dtype=torch.float64, requires_grad=True)
    out = post(u)
    assert not out.y.requires_grad
    assert out.repaired
    assert float(c.residual(out.y).max()) <= 1e-5


def test_equality_completion_exact_and_differentiable():
    # x1 + x2 + x3 = 1.0,  x1 - x2 + 2 x3 = 0.5  -> free: x1, dep: (x2, x3)
    A_free = torch.tensor([[1.0], [1.0]], dtype=torch.float64)
    A_dep = torch.tensor([[1.0, 1.0], [-1.0, 2.0]], dtype=torch.float64)
    b = torch.tensor([1.0, 0.5], dtype=torch.float64)
    layer = EqualityCompletionLayer(A_free, A_dep, b)
    eq_constraint = AffineEqualityConstraint(torch.cat([A_free, A_dep], dim=1), b)

    u_free = torch.randn((32, 1), dtype=torch.float64, requires_grad=True)
    out = layer(u_free)
    assert float(eq_constraint.residual(out.y.detach()).max()) <= 1e-5
    out.y.sum().backward()
    assert u_free.grad is not None and bool(torch.isfinite(u_free.grad).all())


def test_equality_completion_keeps_float64_coefficients():
    A_free = torch.zeros((1, 1), dtype=torch.float64)
    A_dep = torch.ones((1, 1), dtype=torch.float64)
    b = torch.tensor([1.0 + 2.0**-25], dtype=torch.float64)
    layer = EqualityCompletionLayer(A_free, A_dep, b)
    y = layer(torch.zeros_like(A_free)).y
    torch.testing.assert_close(y[:, 1], b, atol=0, rtol=0)


def test_convex_combination_stays_in_simplex():
    verts = torch.tensor([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]], dtype=torch.float64)
    layer = ConvexCombinationLayer(verts)
    c = BudgetSimplex(dim=2, budget=1.0)
    logits = (torch.randn((64, 3), dtype=torch.float64) * 5.0).requires_grad_(True)
    out = layer(logits)
    assert float(c.residual(out.y.detach()).max()) <= 1e-6
    (out.y ** 2).sum().backward()
    assert logits.grad is not None and bool(torch.isfinite(logits.grad).all())


def test_training_losses_and_dual_step():
    c = ClippedDisk()
    y = torch.tensor([[2.0, 2.0]], dtype=torch.float64, requires_grad=True)
    task = (y ** 2).mean()
    sp = SoftPenaltyLoss(weight=10.0)
    assert float(sp(y, task, c).detach()) > float(task.detach())

    pd = PrimalDualLoss(dual_lr=0.5, rho=2.0, init_lambda=1.0)
    loss, mean_v = pd(y, task, c)
    assert float(mean_v) > 0.0
    lam_before = float(pd.lam)
    pd.step_dual(mean_v)
    assert float(pd.lam) > lam_before


def test_unrolled_repair_layer_reduces_violation_and_backpropagates():
    c = ClippedDisk(radius=1.0, offset=0.55)
    layer = UnrolledRepairLayer(c, steps=10, step_size=0.8)
    u = torch.tensor([[0.1, 0.1], [2.5, 2.5], [-3.0, 2.0]], dtype=torch.float64, requires_grad=True)
    raw_max = float(c.residual(u.detach()).max())
    out = layer(u)
    rep_max = float(c.residual(out.y.detach()).max())
    assert rep_max < 1e-3 and rep_max < raw_max
    (out.y ** 2).sum().backward()
    assert u.grad is not None and bool(torch.isfinite(u.grad).all())
    # Must also work cleanly under torch.no_grad() inference
    with torch.no_grad():
        out_inf = layer(u.detach())
        assert float(c.residual(out_inf.y).max()) < 1e-3


def test_unrolled_repair_can_return_before_feasibility():
    c = ClippedDisk()
    layer = UnrolledRepairLayer(c, steps=1, step_size=0.1, tol=1e-6)
    out = layer(torch.tensor([[2.5, 2.5]], dtype=torch.float64))
    assert not out.converged
    assert c.residual(out.y).item() > layer.tol


@pytest.mark.parametrize(
    "constraint",
    [ClippedDisk(radius=1.0, offset=0.55), BudgetSimplex(dim=2, budget=1.0)],
    ids=lambda c: type(c).__name__,
)
def test_radial_repair_preserves_feasible_and_repairs_ood(constraint):
    repair = RadialRepairPostProcess(constraint)
    ood = torch.tensor([[5.0, 5.0], [-10.0, 4.0], [0.0, 0.0]], dtype=torch.float64)
    interior = constraint.interior_point(ref=ood).unsqueeze(0)
    u = torch.cat([interior, ood], dim=0).requires_grad_(True)
    out = repair(u)
    assert not out.y.requires_grad
    assert float(constraint.residual(out.y).max()) <= 1e-5
    # Interior point must remain unchanged
    assert torch.allclose(out.y[0], interior[0], atol=1e-6)
