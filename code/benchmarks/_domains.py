"""Shared domain presets for the two 2D benchmark entry points."""

import math

import torch

from hcml.constraints import Annulus, BallConstraint, ClippedDisk, PlanarConvexSet

DOMAINS = ("clipped-disk", "disk", "ellipse", "polygon", "ellipse-polygon", "annulus")
NORMALS = ((1, 0.20), (-0.25, 1), (-1, -0.10), (0.15, -1))
OFFSETS = (1.13, 0.93, 1.32, 1.12)
AXES = (1.8, 1.05)
ANGLE = math.pi / 6


def make_domain(domain):
    if domain == "clipped-disk":
        return ClippedDisk(radius=1.0, offset=0.55), {"type": "ClippedDisk", "radius": 1.0, "offset": 0.55}
    if domain == "disk":
        return BallConstraint(dim=2, radius=2.0), {"type": "BallConstraint", "dim": 2, "radius": 2.0}
    if domain == "annulus":
        return Annulus(r_inner=1.0, r_outer=2.0), {"type": "Annulus", "r_inner": 1.0, "r_outer": 2.0}
    if domain not in DOMAINS:
        raise ValueError(f"Unknown domain: {domain}")
    params = {
        "semiaxes": AXES if domain != "polygon" else None,
        "angle": ANGLE,
        "normals": NORMALS if domain != "ellipse" else (),
        "offsets": OFFSETS if domain != "ellipse" else (),
    }
    return PlanarConvexSet(**params), {"type": "PlanarConvexSet", **params}


def artifact_names(task, domain):
    suffix = domain.replace("-", "_")
    legacy = (task, domain) in {("prediction", "clipped-disk"), ("generation", "annulus")}
    stem = f"{task}_2d" if legacy else f"{task}_{suffix}_2d"
    return stem, f"{task}_2d_{suffix}"


def sample_convex_target(constraint, n, seed, dtype):
    """Two interior arc modes in feasible radial coordinates, without a repair step."""
    rng = torch.Generator().manual_seed(seed)
    n0 = n // 2
    centers = torch.cat((torch.full((n0,), 0.62, dtype=dtype), torch.full((n - n0,), -2.25, dtype=dtype)))
    concentrations = torch.cat((torch.full((n0,), 0.82, dtype=dtype), torch.full((n - n0,), 0.76, dtype=dtype)))
    angle = centers + 0.33 * torch.randn(n, generator=rng, dtype=dtype)
    frac = (concentrations + 0.11 * torch.randn(n, generator=rng, dtype=dtype)).clamp(0.32, 0.98)
    directions = torch.stack((angle.cos(), angle.sin()), dim=-1)
    return directions * (frac * constraint.boundary_distance(directions)).unsqueeze(-1)
