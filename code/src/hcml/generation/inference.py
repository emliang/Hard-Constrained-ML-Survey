"""Section 3.3.4 Inference-Time Guidance and Projection Correction for Flow Samplers."""

from __future__ import annotations

from collections.abc import Callable

import torch

from ..constraints.base import ConstraintSet, SupportsProjection, require_oracle
from ..spec import GuaranteeSpec
from ._validation import validate_steps


class UnconstrainedFlowSampler:
    """Baseline unconstrained Euler flow sampler (for controlled single-variable comparison)."""

    def __init__(self, steps: int = 40) -> None:
        self.steps = validate_steps(steps)
        self.spec = GuaranteeSpec(
            name="Unconstrained Flow Matching",
            family="3.3",
            guarantee_basis="empirical",
            required_oracles=(),
            scope_assumptions="Unconstrained baseline; no constraint enforcement.",
        )

    @torch.no_grad()
    def sample(
        self,
        drift_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
        x0: torch.Tensor,
    ) -> tuple[torch.Tensor, int]:
        x = x0.clone()
        dt = 1.0 / self.steps
        for k in range(self.steps):
            t = torch.full(x.shape[:-1] + (1,), k * dt, dtype=x.dtype, device=x.device)
            x = x + dt * drift_fn(x, t)
        return x, 0


class GuidedFlowSampler:
    """Section 3.3.4.1: Continuous gradient guidance on predicted clean endpoint x1_hat."""

    def __init__(self, constraint: ConstraintSet, guidance_scale: float = 2.0, steps: int = 40) -> None:
        self.constraint = constraint
        self.guidance_scale = float(guidance_scale)
        self.steps = validate_steps(steps)
        self.spec = GuaranteeSpec(
            name="Continuous Guidance Flow",
            family="3.3.4.1",
            guarantee_basis="empirical",
            required_oracles=("residual",),
            scope_assumptions="Differentiable residual guidance; steers trajectories without guaranteeing exact feasibility.",
        )

    @torch.no_grad()
    def sample(
        self,
        drift_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
        x0: torch.Tensor,
    ) -> tuple[torch.Tensor, int]:
        x = x0.detach().clone()
        dt = 1.0 / self.steps
        for k in range(self.steps):
            t_val = k * dt
            t = torch.full(x.shape[:-1] + (1,), t_val, dtype=x.dtype, device=x.device)
            with torch.enable_grad():
                x_req = x.detach().requires_grad_(True)
                v = drift_fn(x_req, t)
                x1_hat = x_req + (1.0 - t_val) * v
                res = self.constraint.residual(x1_hat)
                energy = (res * res).sum()
                (grad,) = torch.autograd.grad(energy, x_req)
            x = x + dt * (v.detach() - self.guidance_scale * grad)
        return x.detach(), self.steps


class ProjectedFlowSampler:
    """Section 3.3.4.2: Continuous step-wise projection correction onto K."""

    def __init__(
        self,
        constraint: ConstraintSet,
        steps: int = 40,
        project_every: int = 1,
    ) -> None:
        require_oracle(constraint, SupportsProjection, type(self).__name__)
        self.constraint = constraint
        self.steps = validate_steps(steps)
        self.project_every = max(1, int(project_every))
        self.spec = GuaranteeSpec(
            name="Projected Flow Sampling",
            family="3.3.4.2",
            guarantee_basis="by_construction",
            required_oracles=("project",),
            scope_assumptions=(
                f"With exact projection onto {type(constraint).__name__}, the final state and "
                f"states after every {self.project_every} Euler step(s) are feasible. "
                "The initial state must already be feasible to include it; "
                "neither unprojected proposals nor the conditional law are guaranteed."
            ),
        )

    @torch.no_grad()
    def sample(
        self,
        drift_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
        x0: torch.Tensor,
    ) -> tuple[torch.Tensor, int]:
        x = x0.clone()
        dt = 1.0 / self.steps
        proj_calls = 0
        for k in range(self.steps):
            t = torch.full(x.shape[:-1] + (1,), k * dt, dtype=x.dtype, device=x.device)
            x = x + dt * drift_fn(x, t)
            if (k + 1) % self.project_every == 0 or (k + 1) == self.steps:
                x = self.constraint.project(x)  # type: ignore[attr-defined]
                proj_calls += 1
        return x, proj_calls


class SMCSearchFlowSampler:
    """Section 3.3.4.4: Particle resampling / SMC path search guided by endpoint feasibility.

    Runs `num_particles` parallel trajectories per target sample, resamples at intermediate
    checkpoints using exp(-beta * residual(x1_hat)^2) weights, and selects the best particle.
    """

    def __init__(
        self,
        constraint: ConstraintSet,
        steps: int = 40,
        num_particles: int = 6,
        beta: float = 12.0,
        resample_every: int = 8,
        jitter: float = 0.03,
        seed: int = 0,
    ) -> None:
        self.constraint = constraint
        self.steps = validate_steps(steps)
        self.num_particles = int(num_particles)
        self.beta = float(beta)
        self.resample_every = max(1, int(resample_every))
        self.jitter = float(jitter)
        self.seed = int(seed)
        self.spec = GuaranteeSpec(
            name="SMC Particle Search Flow",
            family="3.3.4.4",
            guarantee_basis="empirical",
            required_oracles=("residual",),
            scope_assumptions=(
                f"Returns the least-violating of {self.num_particles} particles per sample. "
                "No per-sample guarantee or lower bound on feasibility probability."
            ),
        )

    @torch.no_grad()
    def sample(
        self,
        drift_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
        x0: torch.Tensor,
    ) -> tuple[torch.Tensor, int]:
        n, d = x0.shape
        k_p = self.num_particles
        gen = torch.Generator(device=x0.device).manual_seed(self.seed)
        # Initialize k_p perturbed particles per requested sample
        noise = torch.randn((n, k_p, d), generator=gen, device=x0.device, dtype=x0.dtype)
        x = x0.unsqueeze(1) + 0.15 * noise
        x[:, 0, :] = x0

        dt = 1.0 / self.steps
        eval_calls = 0
        for step in range(self.steps):
            t_val = step * dt
            flat_x = x.reshape(n * k_p, d)
            t = torch.full((n * k_p, 1), t_val, dtype=x.dtype, device=x.device)
            v = drift_fn(flat_x, t).reshape(n, k_p, d)
            x = x + dt * v

            if (step + 1) % self.resample_every == 0 and (step + 1) < self.steps:
                x1_hat = x + (1.0 - (step + 1) * dt) * v
                res = self.constraint.residual(x1_hat.reshape(n * k_p, d)).reshape(n, k_p)
                eval_calls += k_p
                log_w = -self.beta * (res * res)
                probs = torch.softmax(log_w, dim=-1)
                idx = torch.multinomial(probs, num_samples=k_p, replacement=True, generator=gen)
                x = torch.gather(x, 1, idx.unsqueeze(-1).expand(-1, -1, d))
                # Small exploration jitter decaying toward t=1
                scale = self.jitter * (1.0 - (step + 1) * dt)
                x = x + scale * torch.randn(x.shape, generator=gen, device=x.device, dtype=x.dtype)

        # Select lowest-violation particle per sample
        final_res = self.constraint.residual(x.reshape(n * k_p, d)).reshape(n, k_p)
        eval_calls += k_p
        best_idx = final_res.argmin(dim=-1)
        best_x = x[torch.arange(n, device=x.device), best_idx]
        return best_x, eval_calls


class FinalProjectionFlowSampler:
    """Section 3.4: Hybrid pipeline helper — unconstrained/penalty flow + single final projection."""

    def __init__(self, constraint: ConstraintSet, steps: int = 40, name: str = "Hybrid Flow + Final Projection") -> None:
        require_oracle(constraint, SupportsProjection, type(self).__name__)
        self.constraint = constraint
        self.steps = validate_steps(steps)
        self.spec = GuaranteeSpec(
            name=name,
            family="3.4",
            guarantee_basis="by_construction",
            required_oracles=("project",),
            scope_assumptions=(
                f"Exact projection onto {type(constraint).__name__} enforces only the returned "
                "sample's feasibility, independent of training. Intermediate states and the "
                "conditional law are not guaranteed."
            ),
        )

    @torch.no_grad()
    def sample(
        self,
        drift_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
        x0: torch.Tensor,
    ) -> tuple[torch.Tensor, int]:
        x = x0.clone()
        dt = 1.0 / self.steps
        for k in range(self.steps):
            t = torch.full(x.shape[:-1] + (1,), k * dt, dtype=x.dtype, device=x.device)
            x = x + dt * drift_fn(x, t)
        x = self.constraint.project(x)  # type: ignore[attr-defined]
        return x, 1
