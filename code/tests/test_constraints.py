"""Contract tests for ConstraintSet residuals, projections, boundary rays, and reflections."""

from __future__ import annotations

import pytest
import torch

from hcml.constraints import (
    AffineEqualityConstraint,
    Annulus,
    BallConstraint,
    BoxConstraint,
    BudgetSimplex,
    ClippedDisk,
    HalfspaceConstraint,
    SimplexConstraint,
    SupportsBoundaryRay,
    SupportsProjection,
    SupportsReflection,
    require_oracle,
)
from hcml.functional import project_affine_eq


ALL_PROJECTABLE = [
    BoxConstraint([-1.0, -2.0], [1.5, 0.5]),
    BallConstraint(dim=3, radius=1.5),
    SimplexConstraint(dim=4, total=2.0),
    HalfspaceConstraint([1.0, 2.0], rhs=0.5),
    AffineEqualityConstraint(
        torch.tensor([[1.0, 1.0, 0.0], [0.0, 1.0, -1.0]], dtype=torch.float64),
        torch.tensor([1.0, 0.2], dtype=torch.float64),
    ),
    BudgetSimplex(dim=2, budget=1.0),
    BudgetSimplex(dim=5, budget=3.0),
    ClippedDisk(radius=1.0, offset=0.55),
    Annulus(dim=2, r_inner=1.0, r_outer=2.0),
]


@pytest.mark.parametrize("constraint", ALL_PROJECTABLE, ids=lambda c: type(c).__name__)
def test_projection_feasibility_and_idempotence(constraint):
    gen = torch.Generator().manual_seed(42)
    u = torch.randn((256, constraint.dim), generator=gen, dtype=torch.float64) * 10.0
    # Include exact origin to test zero-norm edge case
    u[0] = 0.0
    y = constraint.project(u)
    assert y.shape == u.shape
    res = constraint.residual(y)
    assert float(res.max()) <= 1e-5, f"Projection left max residual {float(res.max())}"
    # Idempotence: projecting a feasible point moves it negligibly
    y2 = constraint.project(y)
    assert torch.allclose(y, y2, atol=1e-5)


def test_affine_projection_retains_float32_dtype_and_accuracy():
    A = torch.tensor([[1.0, 1.0, 0.0], [0.0, 1.0, -1.0]], dtype=torch.float32)
    b = torch.tensor([1.0, 0.25], dtype=torch.float32)
    constraint = AffineEqualityConstraint(A, b)
    u = torch.tensor(
        [
            [200.0, -200.0, 200.0],
            [-128.0, 24.0, 95.0],
            [64.0, 60.0, -50.0],
            [246.0, -280.0, 18.0],
        ],
        dtype=torch.float32,
        requires_grad=True,
    )

    y = constraint.project(u)
    assert y.dtype == u.dtype and y.device == u.device
    assert float(constraint.residual(y.detach()).max()) <= 1e-5
    # The feasible line is (1 - t, t, t - 0.25); minimize distance along it.
    u64 = u.detach().double()
    t = (1.25 - u64[:, 0] + u64[:, 1] + u64[:, 2]) / 3.0
    expected = torch.stack((1.0 - t, t, t - 0.25), dim=-1).to(u.dtype)
    torch.testing.assert_close(y, expected, atol=1e-6, rtol=0.0)

    y.sum().backward()
    expected_grad = u.new_tensor([-1.0, 1.0, 1.0]).expand_as(u) / 3.0
    torch.testing.assert_close(u.grad, expected_grad)


def test_affine_constraint_preserves_float64_coefficients():
    A = torch.tensor([[1.0 + 2.0**-30, 0.0]], dtype=torch.float64)
    b = torch.tensor([1.0 - 2.0**-32], dtype=torch.float64)
    u = torch.tensor([[0.0, 2.0]], dtype=torch.float64)

    constraint = AffineEqualityConstraint(A, b)
    y = constraint.project(u)
    torch.testing.assert_close(y[:, 0], b / A[0, 0], atol=1e-12, rtol=0.0)
    torch.testing.assert_close(y[:, 1], u[:, 1])
    assert float((y @ A.T - b).abs().max()) <= 1e-12


def test_affine_projection_keeps_a_small_but_resolvable_constraint():
    A = torch.diag(torch.tensor([1.0, 1e-9], dtype=torch.float64))
    b = torch.ones(2, dtype=torch.float64)
    u = torch.zeros((1, 2), dtype=torch.float64)
    y = project_affine_eq(u, A, b)
    torch.testing.assert_close(y @ A.T, b.unsqueeze(0), atol=1e-12, rtol=0)
    with pytest.raises(ValueError, match="Affine projection residual.*exceeds tolerance"):
        project_affine_eq(u, A, b, rcond=1e-8)


def test_affine_projection_checks_residual_after_output_cast():
    A = torch.ones((1, 1), dtype=torch.float64)
    b = torch.tensor([1.0 + 2.0**-25], dtype=torch.float64)
    constraint = AffineEqualityConstraint(A, b, tol=1e-9)
    torch.testing.assert_close(constraint.project(torch.zeros_like(b)), b, atol=0, rtol=0)
    with pytest.raises(ValueError, match="Affine projection residual.*exceeds tolerance"):
        constraint.project(torch.zeros(1, dtype=torch.float32))


def test_affine_projection_allows_consistent_redundant_rows():
    A = torch.tensor([[1.0, 1.0], [2.0, 2.0]], dtype=torch.float64)
    b = torch.tensor([1.0, 2.0], dtype=torch.float64)
    y = project_affine_eq(torch.zeros(2, dtype=torch.float64), A, b)
    torch.testing.assert_close(y, torch.full_like(y, 0.5))


@pytest.mark.parametrize(
    "constraint",
    [
        BoxConstraint([-1.0, -1.0], [2.0, 1.0]),
        BallConstraint(dim=3, radius=1.2),
        BudgetSimplex(dim=3, budget=1.5),
        ClippedDisk(radius=1.0, offset=0.55),
    ],
    ids=lambda c: type(c).__name__,
)
def test_boundary_ray_lands_on_boundary(constraint):
    gen = torch.Generator().manual_seed(7)
    dirs = torch.randn((128, constraint.dim), generator=gen, dtype=torch.float64)
    dirs = dirs / torch.linalg.norm(dirs, dim=-1, keepdim=True)
    center = constraint.interior_point(ref=dirs)
    assert float(constraint.residual(center)) == 0.0
    R = constraint.boundary_distance(dirs)
    assert bool((R > 0).all())
    boundary_pts = center + R.unsqueeze(-1) * dirs
    assert float(constraint.residual(boundary_pts).max()) <= 1e-5
    # Slightly outside along every ray must be infeasible
    outside_pts = center + (R * 1.02).unsqueeze(-1) * dirs
    assert bool((constraint.residual(outside_pts) > 1e-4).all())


@pytest.mark.parametrize(
    "constraint",
    [
        BoxConstraint([-1.0, -2.0], [1.0, 2.0]),
        BallConstraint(dim=2, radius=1.0),
        Annulus(dim=2, r_inner=1.0, r_outer=2.0),
    ],
    ids=lambda c: type(c).__name__,
)
def test_reflection_preserves_feasibility(constraint):
    gen = torch.Generator().manual_seed(11)
    u = torch.randn((256, constraint.dim), generator=gen, dtype=torch.float64) * 6.0
    u[0] = 0.0
    y = constraint.reflect(u)
    assert float(constraint.residual(y).max()) <= 1e-5


def test_require_oracle_fails_fast():
    ann = Annulus(dim=2)
    require_oracle(ann, SupportsProjection, "test")
    require_oracle(ann, SupportsReflection, "test")
    with pytest.raises(TypeError, match="SupportsBoundaryRay"):
        require_oracle(ann, SupportsBoundaryRay, "test")
