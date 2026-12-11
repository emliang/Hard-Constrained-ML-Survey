"""Compare a disk with an annulus under the same inputs and Euler updates."""

import json

import torch

from hcml.constraints import Annulus, BallConstraint
from hcml.generation import FinalProjectionFlowSampler, ProjectedFlowSampler


def examples():
    outer, inner = 2.0, 1.0
    regions = {
        "disk": BallConstraint(dim=2, radius=outer),
        "annulus": Annulus(r_inner=inner, r_outer=outer),
    }
    inputs = torch.tensor([[-0.25, 0.0], [0.25, 0.0]], dtype=torch.float64)
    prediction = {"inputs": inputs[:, 0].tolist()}
    generation = {}
    x0 = torch.tensor([[1.5, 0.0]], dtype=torch.float64)
    velocities = (-3.0, -3.0, -10.0, 3.0)
    steps = len(velocities)
    for name, region in regions.items():
        prediction[name] = region.project(inputs)[:, 0].tolist()
        generation[name] = {}
        samplers = {
            "Final only": FinalProjectionFlowSampler(region, steps=steps),
            "Every step": ProjectedFlowSampler(region, steps=steps),
        }
        for label, sampler in samplers.items():
            states = []

            def drift(x, t):
                states.append(x[0, 0].item())
                vx = velocities[int(t[0, 0].item() * steps)]
                return x.new_tensor([vx, 0.0]).expand_as(x)

            final, calls = sampler.sample(drift, x0)
            generation[name][label] = {"states": [*states, final[0, 0].item()], "calls": calls}
    return {"outer_radius": outer, "inner_radius": inner, "prediction": prediction, "generation": generation}


if __name__ == "__main__":
    print(json.dumps(examples()))
