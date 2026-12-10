"""Compare two repairs of the same infeasible prediction."""

import torch

from hcml.constraints import ClippedDisk
from hcml.prediction import PostHocProjection, RadialRepairPostProcess


if __name__ == "__main__":
    K = ClippedDisk(radius=1.0, offset=0.55)
    u = torch.tensor([[1.5, 0.4]], dtype=torch.float64)

    for repair in (PostHocProjection(K), RadialRepairPostProcess(K)):
        y = repair(u).y
        print(repair.spec.name, y.tolist(), K.residual(y).item())
