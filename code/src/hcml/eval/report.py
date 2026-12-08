"""Machine-readable JSON persistence and Markdown table rendering (never reruns experiments)."""

from __future__ import annotations

import json
import pathlib
from typing import Iterable

from ..spec import EvalRecord


def save_records_json(records: Iterable[EvalRecord], path: pathlib.Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [r.to_dict() for r in records]
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def render_markdown_table(records: list[dict], utility_key: str, utility_label: str) -> str:
    lines = [
        f"| Method | Family | Guarantee | Feasible @ tol | Max Viol. | {utility_label} | Infer (ms/1k) |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for r in records:
        spec = r["spec"]
        util = r["utility_metrics"].get(utility_key, float("nan"))
        ms_per_1k = r["infer_ms_per_sample"] * 1000.0
        lines.append(
            f"| {r['method']} | {spec['family']} | {spec['guarantee_basis']} "
            f"| {r['feasible_rate'] * 100:.1f}% | {r['max_violation']:.2e} "
            f"| {util:.4f} | {ms_per_1k:.2f} |"
        )
    return "\n".join(lines)
