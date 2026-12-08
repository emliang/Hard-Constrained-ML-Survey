"""Typed contracts mirroring the Hard-Constrained ML Survey evaluation framework."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

import torch

GuaranteeBasis = Literal[
    "by_construction",
    "certified",
    "solver_tolerance",
    "convergence",
    "probabilistic",
    "empirical",
]

BackwardMode = Literal[
    "exact_autodiff",
    "implicit",
    "unrolled",
    "straight_through",
    "none_posthoc",
]


@dataclass(frozen=True)
class GuaranteeSpec:
    """Explicit mechanism and guarantee declaration for every enforcer or sampler."""

    name: str
    family: str
    guarantee_basis: GuaranteeBasis
    backward_mode: BackwardMode | None = None
    required_oracles: tuple[str, ...] = ()
    scope_assumptions: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class EnforcerOutput:
    """Standardized return object for prediction enforcers and post-processors."""

    y: torch.Tensor
    repaired: bool = False
    iters: int = 0
    converged: bool = True
    aux: dict[str, Any] = field(default_factory=dict)


@dataclass
class EvalRecord:
    """Four-axis benchmark record: constraint satisfaction, utility, cost, and scope."""

    benchmark: str
    method: str
    spec: GuaranteeSpec
    tolerance: float
    # 1. Constraint satisfaction
    max_violation: float
    mean_violation: float
    feasible_rate: float
    solver_failure_rate: float
    # 2. Output utility
    utility_metrics: dict[str, float]
    # 3. Cost
    train_seconds: float
    infer_ms_per_sample: float
    oracle_calls_per_sample: float
    # 4. Provenance
    seed: int
    device: str
    torch_version: str
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["spec"] = self.spec.to_dict()
        return d
