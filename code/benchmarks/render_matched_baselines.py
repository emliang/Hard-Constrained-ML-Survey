"""Render all benchmark panels for the Code page from saved outputs."""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
import numpy as np
import torch

from hcml.constraints import Annulus, BallConstraint, ClippedDisk, PlanarConvexSet

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Wedge

RESULTS = Path(__file__).resolve().parents[1] / "results"
LAYOUT = Path(__file__).with_name("plot_layout.json")
PASS_COLOR = "#176961"
FAIL_COLOR = "#aa422b"
REFERENCE_COLOR = "#757c77"
SET_STYLE = dict(facecolor="#e6f2ed", edgecolor="#326c61", linewidth=1.35)
EXCLUDED_STYLE = dict(facecolor="#f8f7f4", edgecolor="#a6ada7", linewidth=0.65, hatch="///")


def render_panel(path, values, passed, limit, regions, *, target=None, reference=False):
    fig, ax = plt.subplots(figsize=(3.1, 3.1), dpi=190)
    fig.subplots_adjust(left=0.125, right=0.98, bottom=0.115, top=0.97)
    ax.set(xlim=(-limit, limit), ylim=(-limit, limit), aspect="equal")
    ticks = range(-int(limit), int(limit) + 1)
    ax.set_xticks(list(ticks))
    ax.set_yticks(list(ticks))
    ax.tick_params(color="#8a918e", labelcolor="#444d49", labelsize=11.5, length=2.5, pad=2)
    for spine in ax.spines.values():
        spine.set_color("#d2d4ce")
    ax.set_axisbelow(True)
    ax.grid(color="#e7e9e5", linewidth=0.6)
    for patch in regions:
        ax.add_patch(patch)
    if target is not None:
        ax.scatter(*target.T, s=4, color=REFERENCE_COLOR, alpha=0.15, linewidths=0, zorder=2)
    inside = np.max(np.abs(values), axis=1) <= limit
    passing = inside & passed
    failing = inside & ~passed
    ax.scatter(
        *values[passing].T, s=5, color=REFERENCE_COLOR if reference else PASS_COLOR,
        alpha=0.48, linewidths=0, zorder=3,
    )
    if failing.any():
        ax.scatter(*values[failing].T, s=12, marker="x", color=FAIL_COLOR, alpha=0.68, linewidths=0.8, zorder=4)
    fig.savefig(path, facecolor="#ffffff")
    plt.close(fig)
    return int((~inside).sum())


def render_group(task, stem, asset_key, tensor_group, target_key, layout):
    data = torch.load(RESULTS / f"{stem}_outputs.pt", map_location="cpu", weights_only=True)
    records = {
        row["method"]: row
        for row in json.loads((RESULTS / f"{stem}.json").read_text(encoding="utf-8"))
    }
    params = {key: value for key, value in data["constraint"].items() if key != "type"}
    constraint_type = data["constraint"]["type"]
    if constraint_type == "ClippedDisk":
        constraint = ClippedDisk(**params)
        # The benchmark's clipping normal points at 45 degrees.
        delta = math.acos(constraint.offset / constraint.radius)
        angle = np.linspace(math.pi / 4 + delta, math.pi / 4 + 2 * math.pi - delta, 400)
        arc = constraint.radius * np.column_stack((np.cos(angle), np.sin(angle)))
        cap_angle = np.linspace(math.pi / 4 - delta, math.pi / 4 + delta, 120)
        cap = constraint.radius * np.column_stack((np.cos(cap_angle), np.sin(cap_angle)))
        radius = constraint.radius
        regions = lambda: (Polygon(cap, closed=True, **EXCLUDED_STYLE), Polygon(arc, closed=True, **SET_STYLE))
    elif constraint_type == "Annulus":
        constraint = Annulus(**params)
        radius = constraint.r_outer
        width = radius - constraint.r_inner
        regions = lambda: (
            Circle((0, 0), constraint.r_inner, **EXCLUDED_STYLE),
            Wedge((0, 0), radius, 0, 360, width=width, **SET_STYLE),
        )
    elif constraint_type == "BallConstraint":
        constraint = BallConstraint(**params)
        radius = constraint.radius
        regions = lambda: (Circle((0, 0), radius, **SET_STYLE),)
    elif constraint_type == "PlanarConvexSet":
        constraint = PlanarConvexSet(**params)
        angle = torch.linspace(0, 2 * math.pi, 2049, dtype=torch.float64)
        directions = torch.stack((angle.cos(), angle.sin()), dim=-1)
        distances = constraint.boundary_distance(directions)
        outline = (directions * distances[:, None]).numpy()
        radius = distances.max().item()

        def regions():
            patches = []
            if params["semiaxes"] is not None and params["normals"]:
                a, b = params["semiaxes"]
                patches.append(Ellipse((0, 0), 2 * a, 2 * b, angle=math.degrees(params["angle"]), **EXCLUDED_STYLE))
            patches.append(Polygon(outline, closed=True, **SET_STYLE))
            return patches
    else:
        raise ValueError(f"Unsupported plot geometry: {constraint_type}")

    panels = [panel[:2] for group in layout["matched"] for panel in group["panels"]]
    for group in ("other", "examples_only"):
        panels.extend(panel[:2] for panel in layout[group] if panel[1] in records)
    expected = [method for _, method in panels if method is not None]
    if len(expected) != len(records) or set(expected) != records.keys() or set(expected) != data[tensor_group].keys():
        raise ValueError(f"Plot layout must include every {task} method exactly once.")
    if len({slug for slug, _ in panels}) != len(panels):
        raise ValueError(f"Duplicate {task} plot filename.")
    target = data[target_key]
    limit = 1.4 * radius
    off_frame = {}
    for slug, method in panels:
        points = data[tensor_group][method] if method else target
        passed = constraint.is_feasible(points, tol=data["tol"])
        if method and not math.isclose(passed.sum().item() / len(passed), records[method]["feasible_rate"]):
            raise ValueError(f"Saved feasibility rate disagrees with plotted points: {method}")
        off_frame[slug] = render_panel(
            RESULTS / f"panel-{asset_key}-{slug}.png",
            points.numpy(), passed.numpy(), limit, regions(),
            target=target.numpy() if task == "prediction" else None, reference=method is None,
        )
    return {"limit": limit, "off_frame": off_frame}


if __name__ == "__main__":
    layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
    viewports = {}
    for task, stem, key, tensor_group, target_key in (
        ("prediction", "prediction_ellipse_polygon_2d", "prediction-ellipse-polygon", "predictions", "y_true"),
        ("prediction", "prediction_annulus_2d", "prediction-annulus", "predictions", "y_true"),
        ("generation", "generation_2d", "generation", "samples", "target"),
        ("generation", "generation_ellipse_polygon_2d", "generation-ellipse-polygon", "samples", "target"),
    ):
        viewports[key] = render_group(task, stem, key, tensor_group, target_key, layout[task])
    (RESULTS / "panel_viewports.json").write_text(json.dumps(viewports, indent=2) + "\n", encoding="utf-8")
