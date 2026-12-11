"""Run the package examples and check their numerical outputs."""

import ast
import json
import pathlib
import subprocess
import sys

import pytest

EXAMPLES = pathlib.Path(__file__).resolve().parents[1] / "examples"
EXPECTED = json.loads((EXAMPLES / "expected.json").read_text(encoding="utf-8"))


def run_example(name: str) -> dict[str, str]:
    result = subprocess.run(
        [sys.executable, str(EXAMPLES / name)],
        check=True, capture_output=True, text=True,
    )
    return dict(line.split(": ", 1) for line in result.stdout.splitlines())


def test_clipped_disk_web_example():
    output = run_example("prediction_clipped_disk.py")
    assert output.keys() == EXPECTED["prediction"].keys() | EXPECTED["gradients"].keys()
    for method, expected in EXPECTED["prediction"].items():
        coords, residual = output[method].split(" (residual: ")
        assert [round(v, 3) for v in ast.literal_eval(coords)] == expected
        assert 0 <= float(residual.removesuffix(")")) < 1e-12

    nearest = ast.literal_eval(output["Post-Hoc Projection"].split(" (residual: ")[0])
    for mode, expected in EXPECTED["gradients"].items():
        coords, gradient = output[mode].split(" -> ")
        assert ast.literal_eval(coords) == nearest
        assert ast.literal_eval(gradient) == pytest.approx(expected, rel=0, abs=1e-12)


def test_annulus_web_example():
    output = run_example("generation_annulus.py")
    assert output.keys() == EXPECTED["generation"].keys()
    for method, expected in EXPECTED["generation"].items():
        states, calls = output[method].split(" (projection calls: ")
        assert ast.literal_eval(states) == [[x1, 0.0] for x1 in expected["states"]]
        assert int(calls.removesuffix(")")) == expected["calls"]


def test_annulus_polar_example():
    output = run_example("annulus_polar.py")
    predicted = ast.literal_eval(output["Prediction radii"])
    generated = ast.literal_eval(output["Generation radii"])
    assert predicted == pytest.approx([1.5, 1.731058578630005])
    assert len(generated) == 4
    assert all(1.0 < radius < 2.0 for radius in generated)


def test_convex_nonconvex_web_example():
    result = subprocess.run(
        [sys.executable, str(EXAMPLES / "convex_nonconvex.py")],
        check=True, capture_output=True, text=True,
    )
    geometry = json.loads(result.stdout)
    assert geometry == EXPECTED["geometry"]

    prediction = geometry["prediction"]
    assert prediction["disk"] == prediction["inputs"]
    assert abs(prediction["annulus"][1] - prediction["annulus"][0]) > abs(
        prediction["inputs"][1] - prediction["inputs"][0]
    )

    for name, trace in geometry["generation"].items():
        lower = geometry["inner_radius"] if name == "annulus" else 0.0
        upper = geometry["outer_radius"]
        terminal = trace["Final only"]["states"]
        stepwise = trace["Every step"]["states"]
        assert lower <= abs(terminal[-1]) <= upper
        assert all(lower <= abs(value) <= upper for value in stepwise)
        assert any(not lower <= abs(value) <= upper for value in terminal[1:-1])
