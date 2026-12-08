"""hcml: Minimal PyTorch primitives and benchmarks for Hard-Constrained Machine Learning."""

from . import constraints, eval, functional, generation, prediction
from .spec import BackwardMode, EnforcerOutput, EvalRecord, GuaranteeBasis, GuaranteeSpec

__version__ = "0.1.0"

__all__ = [
    "BackwardMode",
    "EnforcerOutput",
    "EvalRecord",
    "GuaranteeBasis",
    "GuaranteeSpec",
    "__version__",
    "constraints",
    "eval",
    "functional",
    "generation",
    "prediction",
]
