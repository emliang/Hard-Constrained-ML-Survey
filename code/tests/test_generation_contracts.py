"""Contract tests for Generation samplers: end-to-end feasibility and distribution metrics."""

from __future__ import annotations

import math

import pytest
import torch

from hcml.constraints import Annulus
from hcml.eval import sliced_w2
from hcml.generation import (
    AnnulusPolarMap,
    FinalProjectionFlowSampler,
    GuidedFlowSampler,
    PenaltyFlowLoss,
    ProjectedFlowSampler,
    ReflectedFlowSampler,
    ReparamFlowSampler,
    SMCSearchFlowSampler,
    UnconstrainedFlowSampler,
    VelocityMLP,
)


@pytest.mark.parametrize(
    "sampler",
    [UnconstrainedFlowSampler, GuidedFlowSampler, ProjectedFlowSampler,
     ReflectedFlowSampler, ReparamFlowSampler, SMCSearchFlowSampler, FinalProjectionFlowSampler],
)
@pytest.mark.parametrize("steps", [0, -1, 1.5, True])
def test_samplers_reject_invalid_step_counts(sampler, steps):
    annulus = Annulus()
    args = () if sampler is UnconstrainedFlowSampler else (annulus,)
    if sampler is ReparamFlowSampler:
        args = (AnnulusPolarMap(annulus).decode,)
    with pytest.raises(ValueError, match="steps must be a positive integer"):
        sampler(*args, steps=steps)


def test_reflected_and_projected_and_reparam_enforce_annulus_feasibility():
    ann = Annulus(dim=2, r_inner=1.0, r_outer=2.0)
    torch.manual_seed(0)
    model = VelocityMLP(dim=2, hidden=32).double()
    x0 = torch.randn((128, 2), dtype=torch.float64) * 3.0

    # 3.3.2.1 Reflected Flow
    ref_sampler = ReflectedFlowSampler(ann, steps=15)
    x_ref, calls = ref_sampler.sample(model, x0)
    assert calls == 16
    assert float(ann.residual(x_ref).max()) <= 1e-5

    # 3.3.4.2 Projected Flow
    proj_sampler = ProjectedFlowSampler(ann, steps=15, project_every=3)
    x_proj, pcalls = proj_sampler.sample(model, x0)
    assert pcalls == 5
    assert float(ann.residual(x_proj).max()) <= 1e-5

    # 3.3.3 Polar Reparameterization
    pmap = AnnulusPolarMap(ann)
    reparam = ReparamFlowSampler(pmap.decode, steps=15)
    x_rep, rcalls = reparam.sample(model, x0)
    assert rcalls == 1
    assert float(ann.residual(x_rep).max()) <= 1e-5
    # Encode-decode round trip inside open annulus
    x_mid = torch.tensor([[1.5, 0.0], [0.0, -1.3], [-1.1, 1.1]], dtype=torch.float64)
    assert torch.allclose(pmap.decode(pmap.encode(x_mid)), x_mid, atol=1e-5)


def test_guided_sampler_and_penalty_flow_loss():
    ann = Annulus(dim=2, r_inner=1.0, r_outer=2.0)
    torch.manual_seed(1)
    model = VelocityMLP(dim=2, hidden=32).double()
    x1 = ann.project(torch.randn((64, 2), dtype=torch.float64) * 2.0)
    x0 = torch.randn((64, 2), dtype=torch.float64)

    ploss = PenaltyFlowLoss(penalty_weight=10.0)
    loss = ploss(model, x1, x0, ann)
    assert torch.isfinite(loss)
    loss.backward()

    guided = GuidedFlowSampler(ann, guidance_scale=1.5, steps=10)
    with torch.no_grad():
        samples, gcalls = guided.sample(model, x0)
    assert gcalls == 10
    assert not samples.requires_grad
    assert bool(torch.isfinite(samples).all())


def test_sliced_w2_zero_on_identical_distribution():
    torch.manual_seed(2)
    a = torch.randn((200, 2), dtype=torch.float64)
    assert sliced_w2(a, a) == 0.0
    assert sliced_w2(a, a + 2.0) > 1.0


def test_sliced_w2_preserves_float64_sample_differences():
    a = torch.ones((16, 2), dtype=torch.float64)
    assert 0.0 < sliced_w2(a, a + 1e-9) < 2e-9


def test_smc_search_and_final_projection_samplers():
    ann = Annulus(dim=2, r_inner=1.0, r_outer=2.0)
    torch.manual_seed(3)
    model = VelocityMLP(dim=2, hidden=32).double()
    x0 = torch.randn((64, 2), dtype=torch.float64) * 2.0

    smc = SMCSearchFlowSampler(ann, steps=12, num_particles=6, resample_every=4, seed=0)
    assert smc.spec.guarantee_basis == "empirical"
    x_smc, scalls = smc.sample(model, x0)
    assert x_smc.shape == x0.shape
    assert scalls > 0
    assert bool(torch.isfinite(x_smc).all())

    hyb = FinalProjectionFlowSampler(ann, steps=12)
    x_hyb, hcalls = hyb.sample(model, x0)
    assert hcalls == 1
    assert float(ann.residual(x_hyb).max()) <= 1e-5


def test_projection_schedules_differ_before_the_feasible_endpoint():
    ann = Annulus()
    x0 = torch.tensor([[1.5, 0.0]], dtype=torch.float64)
    before_step = []

    def drift(x, _t):
        before_step.append(x.clone())
        return x.new_tensor([-3.0, 0.0]).expand_as(x)

    final, calls = FinalProjectionFlowSampler(ann, steps=4).sample(drift, x0)
    assert calls == 1 and bool(ann.is_feasible(final).all())
    assert not bool(ann.is_feasible(torch.cat(before_step)).all())

    before_step.clear()
    final, calls = ProjectedFlowSampler(ann, steps=4).sample(drift, x0)
    assert calls == 4 and bool(ann.is_feasible(final).all())
    assert bool(ann.is_feasible(torch.cat(before_step)).all())


def test_polar_annulus_decoder_is_periodic_and_feasible():
    ann = Annulus()
    decoder = AnnulusPolarMap(ann)
    latent = torch.tensor([[0.0, 0.0], [0.0, 2.0 * math.pi]], dtype=torch.float64)
    first, second = decoder.decode(latent)
    torch.testing.assert_close(first, second, atol=1e-14, rtol=0)
    assert bool(ann.is_feasible(first))
