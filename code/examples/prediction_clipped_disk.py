"""Compare two repairs of the same infeasible prediction."""

import torch

from hcml.constraints import ClippedDisk
from hcml.prediction import (
    DifferentiableProjectionLayer,
    PostHocProjection,
    RadialRepairPostProcess,
)


if __name__ == "__main__":
    K = ClippedDisk(radius=1.0, offset=0.55)
    u = torch.tensor([[1.5, 0.4]], dtype=torch.float64)

    for repair in (PostHocProjection(K), RadialRepairPostProcess(K)):
        y = repair(u).y
        print(f"{repair.spec.name}: {y[0].tolist()} (residual: {K.residual(y).item():.3g})")

    u.requires_grad_()
    for mode in ("exact_autodiff", "straight_through"):
        layer = DifferentiableProjectionLayer(K, backward_mode=mode)
        y = layer(u).y
        (grad,) = torch.autograd.grad(y[0, 0], u)
        print(f"{mode}: {y[0].tolist()} -> {grad[0].tolist()}")
