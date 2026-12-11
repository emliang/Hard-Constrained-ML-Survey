"""Polar coordinates shared by the two annulus examples."""

import torch

from .toy2d import Annulus


class AnnulusPolarMap:
    """Polar decoder from R^2 into the annulus; not a global bijection.

    Encodes x = (r cos theta, r sin theta) -> z = (logit((r - r_in)/(r_out - r_in)), theta)
    (with a clamped radial fraction). The decoder is periodic in theta and returns
    feasible radii in [r_in, r_out], up to floating-point error.
    """

    def __init__(self, annulus: Annulus, eps: float = 1e-4) -> None:
        if annulus.dim != 2:
            raise ValueError("AnnulusPolarMap is defined for 2D Annulus.")
        self.annulus = annulus
        self.eps = float(eps)

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        r = torch.linalg.norm(x, dim=-1)
        frac = (r - self.annulus.r_inner) / (self.annulus.r_outer - self.annulus.r_inner)
        frac = torch.clamp(frac, min=self.eps, max=1.0 - self.eps)
        u_r = torch.logit(frac)
        theta = torch.atan2(x[..., 1], x[..., 0])
        return torch.stack([u_r, theta], dim=-1)

    def decode(self, z: torch.Tensor) -> torch.Tensor:
        u_r = z[..., 0]
        theta = z[..., 1]
        r = self.annulus.r_inner + (self.annulus.r_outer - self.annulus.r_inner) * torch.sigmoid(u_r)
        return torch.stack([r * torch.cos(theta), r * torch.sin(theta)], dim=-1)
