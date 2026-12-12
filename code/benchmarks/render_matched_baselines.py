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


def convex_outline(constraint):
    angle = torch.linspace(0, 2 * math.pi, 2049, dtype=torch.float64)
    directions = torch.stack((angle.cos(), angle.sin()), dim=-1)
    distances = constraint.boundary_distance(directions)
    return (directions * distances[:, None]).numpy(), distances.max().item()


def render_group(task, stem, asset_key, layout):
    tensor_group, target_key = ("predictions", "y_true") if task == "prediction" else ("samples", "target")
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
        outline, radius = convex_outline(constraint)

        def regions():
            patches = []
            if params["semiaxes"] is not None and params["normals"]:
                a, b = params["semiaxes"]
                patches.append(Ellipse((0, 0), 2 * a, 2 * b, angle=math.degrees(params["angle"]), **EXCLUDED_STYLE))
            patches.append(Polygon(outline, closed=True, **SET_STYLE))
            return patches
    else:
        raise ValueError(f"Unsupported plot geometry: {constraint_type}")

    panels = [panel[:2] for panel in layout["matched"]]
    for group in ("other", "examples_only"):
        panels.extend(panel[:2] for panel in layout[group] if panel[1] in records)
    expected = [method for _, method in panels if method is not None]
    if len(expected) != len(records) or set(expected) != records.keys() or set(expected) != data[tensor_group].keys():
        raise ValueError(f"Plot layout must include every {task} method exactly once.")
    if len({slug for slug, _ in panels}) != len(panels):
        raise ValueError(f"Duplicate {task} plot filename.")
    target = data[target_key]
    limit = 1.4 * radius
    if task == "prediction":
        # Every animated starting point must also fit in the static comparison.
        limit = max(limit, 1.04 * data[tensor_group]["Unconstrained MLP"].abs().max().item())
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


def refresh_endpoints(layout):
    """Use exact returned samples at the last frame, not the quantized replay positions."""
    source = RESULTS.parents[1] / "web" / "assets" / "benchmark-frames.json"
    if not source.exists():
        return  # The standalone package does not include the website.
    scenes = json.loads(source.read_text(encoding="utf-8"))
    methods = {slug: name for slug, name, *_ in layout["matched"] + layout["other"]}
    for study in layout["studies"].values():
        data = torch.load(RESULTS / (study["stem"] + "_outputs.pt"), map_location="cpu", weights_only=True)
        scene = scenes[study["domain"]]
        if data["constraint"]["type"] == "PlanarConvexSet":
            params = {k: v for k, v in data["constraint"].items() if k != "type"}
            outline, _ = convex_outline(PlanarConvexSet(**params))
            scene["outline"] = outline.tolist()
        for key, run in scene["runs"].items():
            samples = data["samples"][methods[layout["playback"][key]]]
            if "endpoint" in run and run["endpoint"] != samples.tolist():
                raise ValueError(f"Record new {study['domain']} trajectories before replacing {key} endpoints.")
            run["endpoint"] = samples.tolist()
    source.write_text(json.dumps(scenes, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
    viewports = {}
    for task, config in layout.items():
        for key, study in config["studies"].items():
            viewports[key] = render_group(task, study["stem"], key, config)
    (RESULTS / "panel_viewports.json").write_text(json.dumps(viewports, indent=2) + "\n", encoding="utf-8")
    refresh_endpoints(layout["generation"])
