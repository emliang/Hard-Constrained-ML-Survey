"""Trace two projection schedules for the same Euler flow."""

import torch

from hcml.constraints import Annulus
from hcml.generation import FinalProjectionFlowSampler, ProjectedFlowSampler


def trace(sampler, x0):
    states = []

    def drift(x, _t):
        states.append(x.clone())
        return x.new_tensor([-3.0, 0.0]).expand_as(x)

    final, calls = sampler.sample(drift, x0)
    return torch.cat([*states, final]), calls


if __name__ == "__main__":
    K = Annulus(r_inner=1.0, r_outer=2.0)
    x0 = torch.tensor([[1.5, 0.0]], dtype=torch.float64)
    terminal = FinalProjectionFlowSampler(K, steps=4)
    stepwise = ProjectedFlowSampler(K, steps=4, project_every=1)

    for label, sampler in [("Final only", terminal), ("Every step", stepwise)]:
        states, calls = trace(sampler, x0)
        print(f"{label}: {states.tolist()} (projection calls: {calls})")
