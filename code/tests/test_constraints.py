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


ALL_PROJECTABLE = [
    BoxConstraint([-1.0, -2.0], [1.5, 0.5]),
    BallConstraint(dim=3, radius=1.5),
    SimplexConstraint(dim=4, total=2.0),
    HalfspaceConstraint([1.0, 2.0], rhs=0.5),
    AffineEqualityConstraint(torch.tensor([[1.0, 1.0, 0.0], [0.0, 1.0, -1.0]]), torch.tensor([1.0, 0.2])),
    BudgetSimplex(dim=2, budget=1.0),
    BudgetSimplex(dim=5, budget=3.0),
    ClippedDisk(radius=1.0, offset=0.55),
    Annulus(dim=2, r_inner=1.0, r_outer=2.0),
]


@pytest.mark.parametrize("constraint", ALL_PROJECTABLE, ids=lambda c: type(c).__name__)
def test_projection_feasibility_and_idempotence(constraint):
    gen = torch.Generator().manual_seed(42)
    u = torch.randn((256, constraint.dim), generator=gen) * 10.0
    # Include exact origin to test zero-norm edge case
    u[0] = 0.0
    y = constraint.project(u)
    assert y.shape == u.shape
    res = constraint.residual(y)
    assert float(res.max()) <= 1e-5, f"Projection left max residual {float(res.max())}"
    # Idempotence: projecting a feasible point moves it negligibly
    y2 = constraint.project(y)
    assert torch.allclose(y, y2, atol=1e-5)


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
    dirs = torch.randn((128, constraint.dim), generator=gen)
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
    u = torch.randn((256, constraint.dim), generator=gen) * 6.0
    u[0] = 0.0
    y = constraint.reflect(u)
    assert float(constraint.residual(y).max()) <= 1e-5


def test_require_oracle_fails_fast():
    ann = Annulus(dim=2)
    require_oracle(ann, SupportsProjection, "test")
    require_oracle(ann, SupportsReflection, "test")
    with pytest.raises(TypeError, match="SupportsBoundaryRay"):
        require_oracle(ann, SupportsBoundaryRay, "test")
