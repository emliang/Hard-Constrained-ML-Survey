"""Annulus-only decoders for prediction and generation, without training."""

import torch

from hcml.constraints import Annulus
from hcml.generation import AnnulusPolarMap, ReparamFlowSampler
from hcml.prediction import AnnulusPolarHead


if __name__ == "__main__":
    ring = Annulus(r_inner=1.0, r_outer=2.0)
    logits = torch.tensor([[0.0, 0.0], [1.0, torch.pi / 2]], dtype=torch.float64)
    predictions = AnnulusPolarHead(ring)(logits).y

    # A prescribed angular velocity illustrates the sampler, not a fitted flow.
    def rotate(z, t):
        return z.new_tensor([0.0, torch.pi / 2]).expand_as(z)

    starts = torch.randn(4, 2, dtype=torch.float64, generator=torch.Generator().manual_seed(42))
    flow = ReparamFlowSampler(AnnulusPolarMap(ring).decode, steps=4)
    samples, _ = flow.sample(rotate, starts)
    for label, points in (("Prediction", predictions), ("Generation", samples)):
        assert ring.is_feasible(points).all()
        print(f"{label} radii: {points.norm(dim=-1).tolist()}")
