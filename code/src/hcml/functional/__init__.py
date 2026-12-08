from .completion import linear_equality_complete
from .gauge import gauge_map, inverse_gauge_map, squash_to_ball
from .projection import (
    project_affine_eq,
    project_ball,
    project_box,
    project_budget_simplex,
    project_dykstra,
    project_halfspace,
    project_simplex,
)

__all__ = [
    "gauge_map",
    "inverse_gauge_map",
    "linear_equality_complete",
    "project_affine_eq",
    "project_ball",
    "project_box",
    "project_budget_simplex",
    "project_dykstra",
    "project_halfspace",
    "project_simplex",
    "squash_to_ball",
]
