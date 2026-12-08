"""ConstraintSet abstraction and optional geometric oracle protocols."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

import torch


class ConstraintSet(ABC):
    """Base protocol for a feasible set K (optionally parameterized by instance x).

    All tensor inputs follow batch-first convention: (*batch, dim).
    """

    dim: int

    @abstractmethod
    def residual(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor:
        """Return nonnegative pointwise constraint violation of shape (*batch,).

        Zero iff y satisfies all modeled equality and inequality constraints.
        """

    def is_feasible(
        self,
        y: torch.Tensor,
        x: torch.Tensor | None = None,
        tol: float = 1e-6,
    ) -> torch.Tensor:
        """Boolean tensor of shape (*batch,) indicating residual <= tol."""
        return self.residual(y, x) <= tol


@runtime_checkable
class SupportsProjection(Protocol):
    def project(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor: ...


@runtime_checkable
class SupportsBoundaryRay(Protocol):
    def interior_point(self, x: torch.Tensor | None = None, *, ref: torch.Tensor | None = None) -> torch.Tensor: ...
    def boundary_distance(self, u: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor: ...


@runtime_checkable
class SupportsReflection(Protocol):
    def reflect(self, y: torch.Tensor, x: torch.Tensor | None = None) -> torch.Tensor: ...


def require_oracle(constraint: ConstraintSet, protocol: type, caller: str) -> None:
    """Fail fast when a mechanism requires an oracle not implemented by the constraint."""
    if not isinstance(constraint, protocol):
        raise TypeError(
            f"{caller} requires {protocol.__name__}, which {type(constraint).__name__} does not implement."
        )
