import math

import pytest
import torch

from hcml.constraints import PlanarConvexSet


@pytest.mark.parametrize("axes,normals,offsets", [
    ((1.8, 1.05), ((1, 0.2), (-0.25, 1), (-1, -0.1), (0.15, -1)), (1.13, 0.93, 1.32, 1.12)),
    ((1.8, 1.05), (), ()),
    (None, ((1, 0.2), (-0.25, 1), (-1, -0.1), (0.15, -1)), (1.13, 0.93, 1.32, 1.12)),
])
def test_projection_matches_convex_variational_inequality(axes, normals, offsets):
    domain = PlanarConvexSet(axes, math.pi / 6, normals, offsets)
    raw = torch.randn((4, 16, 2), dtype=torch.float64, generator=torch.Generator().manual_seed(39)) * 2.5
    projected = domain.project(raw)
    assert projected.shape == raw.shape
    assert domain.residual(projected).max().item() < 1e-12

    angle = torch.linspace(0, 2 * math.pi, 256, dtype=raw.dtype)
    directions = torch.stack((angle.cos(), angle.sin()), dim=-1)
    anchors = directions * domain.boundary_distance(directions)[:, None]
    assert domain.residual(anchors).max().item() < 1e-12
    # At the Euclidean projection, the correction makes a nonacute angle with every feasible direction.
    witness = ((raw - projected)[..., None, :] * (anchors - projected[..., None, :])).sum(dim=-1)
    assert witness.max().item() < 1e-11
    torch.testing.assert_close(domain.project(projected), projected, rtol=0, atol=1e-12)


def test_intersection_has_curved_edges_facets_and_polygon_vertices():
    domain = PlanarConvexSet(
        (1.8, 1.05), math.pi / 6, ((1, 0.2), (-0.25, 1), (-1, -0.1), (0.15, -1)), (1.13, 0.93, 1.32, 1.12),
    )
    angle = torch.linspace(0, 2 * math.pi, 513, dtype=torch.float64)
    direction = torch.stack((angle.cos(), angle.sin()), dim=-1)
    boundary = direction * domain.boundary_distance(direction)[:, None]
    ellipse = ((boundary @ domain._rotation / domain._axes).square().sum(dim=-1) - 1).abs() < 1e-10
    facets = (boundary @ domain._a.T - domain._b).abs() < 1e-10
    assert (ellipse & ~facets.any(dim=-1)).any()
    assert facets[~ellipse].any(dim=0).all()
    ends = domain._base[:, None, :] + domain._tangent[:, None, :] * domain._interval[..., None]
    assert (((ends @ domain._a.T - domain._b).abs() < 1e-10).sum(dim=-1) > 1).any()


def test_plane_requires_bounded_polygon_or_ellipse():
    with pytest.raises(ValueError, match="bounded"):
        PlanarConvexSet(normals=((1, 0), (0, 1), (-1, 0)), offsets=(1, 1, 1))
