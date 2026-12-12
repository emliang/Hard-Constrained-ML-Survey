"""Verify that saved baseline pairs actually differ only by the final projector."""

import base64
import json
import zlib
from pathlib import Path

import pytest
import torch

from hcml.constraints import Annulus, BallConstraint, ClippedDisk, PlanarConvexSet
from hcml.eval.metrics import sliced_w2
from hcml.generation import InteriorGaugeMap
from hcml.prediction import AnnulusPolarHead, RadialRepairPostProcess, UnrolledRepairLayer

RESULTS = Path(__file__).resolve().parents[1] / "results"


def load_outputs(stem):
    return torch.load(RESULTS / f"{stem}_outputs.pt", map_location="cpu", weights_only=True)


def load_records(stem):
    rows = json.loads((RESULTS / f"{stem}.json").read_text(encoding="utf-8"))
    return {row["method"]: row for row in rows}


def check_projected_pair(stem, tensor_group, constraint, raw, projected):
    outputs = load_outputs(stem)
    samples = outputs[tensor_group]
    rows = load_records(stem)
    torch.testing.assert_close(samples[projected], constraint.project(samples[raw]), rtol=0, atol=1e-12)
    assert bool(constraint.is_feasible(samples[projected], tol=outputs["tol"]).all())
    assert rows[raw]["train_seconds"] == rows[projected]["train_seconds"]
    assert rows[projected]["oracle_calls_per_sample"] == 1


def test_soft_penalty_projection_reuses_the_saved_predictions():
    check_projected_pair(
        "prediction_2d", "predictions", ClippedDisk(),
        "Soft-Penalty Training (2.1.1)", "Soft Penalty + Projection (2.5)",
    )


def test_final_only_projection_reuses_the_saved_flow_outputs():
    check_projected_pair(
        "generation_2d", "samples", Annulus(), "Unconstrained Flow", "Final-Only Projection",
    )


@pytest.mark.parametrize("raw, projected", [
    ("Unconstrained MLP", "Post-Hoc Projection (2.4.2)"),
    ("Soft-Penalty Training (2.1.1)", "Soft Penalty + Projection (2.5)"),
    ("Primal-Dual Lagrangian (2.1.2)", "Hybrid Primal-Dual + Proj (2.5)"),
])
def test_annulus_prediction_projection_pairs(raw, projected):
    check_projected_pair("prediction_annulus_2d", "predictions", Annulus(), raw, projected)


@pytest.mark.parametrize("raw, projected", [
    ("Unconstrained Flow", "Final-Only Projection"),
    ("Penalty Flow (3.3.1)", "Hybrid Penalty + Proj (3.4)"),
])
def test_disk_generation_projection_pairs(raw, projected):
    check_projected_pair("generation_disk_2d", "samples", BallConstraint(dim=2, radius=2.0), raw, projected)


def test_generation_domains_share_reference_and_raw_outputs():
    ring = load_outputs("generation_2d")
    disk = load_outputs("generation_disk_2d")
    assert torch.equal(ring["target"], disk["target"])
    assert torch.equal(ring["samples"]["Unconstrained Flow"], disk["samples"]["Unconstrained Flow"])
    assert (
        load_records("generation_2d")["Unconstrained Flow"]["utility_metrics"]["sliced_w2"]
        == load_records("generation_disk_2d")["Unconstrained Flow"]["utility_metrics"]["sliced_w2"]
    )


@pytest.mark.parametrize("left, right", [
    ("prediction_2d", "prediction_annulus_2d"),
    ("generation_disk_2d", "generation_2d"),
])
def test_shared_methods_match_evaluation_protocol(left, right):
    a, b = load_records(left), load_records(right)
    common = a.keys() & b.keys()
    # The archived clipped-disk notebook predates the post-hoc descent control.
    expected = b.keys() - {"Annulus Polar Head (2.3)"} if left.startswith("prediction") else a.keys()
    if left == "prediction_2d" and "Post-hoc residual descent" not in a:
        expected.discard("Post-hoc residual descent")
    assert expected == common
    protocol = (
        "dtype", "platform", "torch_intraop_threads", "inference_batch_size",
        "inference_warmups", "inference_repeats", "inference_aggregation", "inference_grad_mode",
    )
    for method in common:
        p, q = a[method], b[method]
        for key in ("seed", "tolerance", "device", "torch_version"):
            assert p[key] == q[key]
        for key in protocol:
            assert p["extra"][key] == q["extra"][key]
        for key in ("family", "guarantee_basis", "backward_mode"):
            assert p["spec"][key] == q["spec"][key]


@pytest.mark.parametrize("stem, tensor_group, target_key, constraint", [
    ("prediction_annulus_2d", "predictions", "y_true", Annulus()),
    ("generation_disk_2d", "samples", "target", BallConstraint(dim=2, radius=2.0)),
])
def test_new_benchmark_records_match_saved_outputs(stem, tensor_group, target_key, constraint):
    blob = load_outputs(stem)
    rows = json.loads((RESULTS / f"{stem}.json").read_text(encoding="utf-8"))
    assert len(rows) == len(blob[tensor_group])
    assert {row["method"] for row in rows} == blob[tensor_group].keys()
    target = blob[target_key]
    assert target.shape == (800, 2) and target.dtype == torch.float64
    assert bool(constraint.is_feasible(target, tol=blob["tol"]).all())
    for row in rows:
        output = blob[tensor_group][row["method"]]
        assert output.shape == target.shape and output.dtype == target.dtype
        assert bool(output.isfinite().all())
        residual = constraint.residual(output)
        assert blob["tol"] == row["tolerance"] == 1e-6
        assert row["seed"] == blob["seed"] == 42
        assert row["feasible_rate"] == (residual <= blob["tol"]).sum().item() / len(output)
        assert row["max_violation"] == pytest.approx(residual.max().item(), rel=0, abs=1e-12)
        meta = row["extra"]
        assert meta["inference_batch_size"] == 800 and meta["torch_intraop_threads"] == 1
        assert (meta["inference_warmups"], meta["inference_repeats"], meta["inference_aggregation"]) == (3, 15, "median")
        if tensor_group == "predictions":
            assert row["utility_metrics"]["mse"] == pytest.approx(((output - target) ** 2).mean().item())
        else:
            assert meta["euler_steps"] == (0 if row["method"] == "Projected Gaussian prior" else 35)
            assert row["utility_metrics"]["sliced_w2"] == pytest.approx(sliced_w2(output, target, seed=42))


@pytest.mark.parametrize("stem, group, ref, method_pairs", [
    ("prediction_ellipse_polygon_2d", "predictions", "y_true", (
        ("Unconstrained MLP", "Post-Hoc Projection (2.4.2)"),
        ("Soft-Penalty Training (2.1.1)", "Soft Penalty + Projection (2.5)"),
        ("Primal-Dual Lagrangian (2.1.2)", "Hybrid Primal-Dual + Proj (2.5)"),
    )),
    ("generation_ellipse_polygon_2d", "samples", "target", (
        ("Unconstrained Flow", "Final-Only Projection"),
        ("Penalty Flow (3.3.1)", "Hybrid Penalty + Proj (3.4)"),
    )),
])
def test_intersection_benchmark_records_and_projection_pairs(stem, group, ref, method_pairs):
    blob, records = load_outputs(stem), load_records(stem)
    geometry = dict(blob["constraint"])
    assert geometry.pop("type") == "PlanarConvexSet"
    domain, target = PlanarConvexSet(**geometry), blob[ref]
    outputs = blob[group]
    assert records.keys() == outputs.keys()
    assert target.shape == (800, 2) and bool(domain.is_feasible(target, tol=blob["tol"]).all())
    for name, output in outputs.items():
        row = records[name]
        residual = domain.residual(output)
        assert output.shape == target.shape and output.dtype == torch.float64 and output.isfinite().all()
        assert row["tolerance"] == blob["tol"] == 1e-6
        assert row["feasible_rate"] == (residual <= blob["tol"]).sum().item() / len(output)
        assert row["max_violation"] == pytest.approx(residual.max().item(), rel=0, abs=1e-12)
        if group == "predictions":
            assert row["utility_metrics"]["mse"] == pytest.approx(((output - target) ** 2).mean().item())
        else:
            assert row["utility_metrics"]["sliced_w2"] == pytest.approx(sliced_w2(output, target, seed=42))
    for raw, projected in method_pairs:
        torch.testing.assert_close(outputs[projected], domain.project(outputs[raw]), rtol=0, atol=1e-12)
        assert records[raw]["train_seconds"] == records[projected]["train_seconds"]
        assert records[projected]["spec"]["guarantee_basis"] == "solver_tolerance"


SHARED_GENERATION = {
    "Projected Gaussian prior",
    "Projection every 5 steps (3.3.4.2)",
    "Unconstrained Flow",
    "Final-Only Projection",
    "Penalty Flow (3.3.1)",
    "Guided Flow (3.3.4.1)",
    "Projected Flow (3.3.4.2)",
    "SMC Particle Search (3.3.4.4)",
    "Hybrid Penalty + Proj (3.4)",
}
ANNULUS_ADDITIONAL = {"Reflected Flow (3.3.2.1)", "Polar Param. Flow (3.3.3)"}
CONVEX_ADDITIONAL = {"Gauge Param. Flow (3.3.3)"}


@pytest.mark.parametrize("stem", ["generation_2d", "generation_ellipse_polygon_2d"])
def test_generation_projection_controls(stem):
    blob, rows = load_outputs(stem), load_records(stem)
    params = dict(blob["constraint"])
    kind = params.pop("type")
    domain = {"Annulus": Annulus, "PlanarConvexSet": PlanarConvexSet}[kind](**params)
    prior = rows["Projected Gaussian prior"]
    observed = blob["samples"][prior["method"]]
    torch.testing.assert_close(observed, domain.project(blob["gaussian_starts"]), atol=1e-12, rtol=0)
    assert prior["extra"]["prior_space"] == "ambient" and prior["oracle_calls_per_sample"] == 1
    assert prior["train_seconds"] == prior["extra"]["train_size"] == prior["extra"]["train_updates"] == prior["extra"]["euler_steps"] == 0
    assert prior["utility_metrics"]["sliced_w2"] == pytest.approx(sliced_w2(observed, blob["target"], seed=42))
    for name, calls in [("Final-Only Projection", 1), ("Projection every 5 steps (3.3.4.2)", 7),
                        ("Projected Flow (3.3.4.2)", 35)]:
        row = rows[name]
        assert row["extra"]["euler_steps"] == 35 and row["oracle_calls_per_sample"] == calls
        assert row["train_seconds"] == rows["Unconstrained Flow"]["train_seconds"]
        assert domain.is_feasible(blob["samples"][name], tol=row["tolerance"]).all()


def test_displayed_generation_common_methods_and_inference_budget():
    convex = load_records("generation_ellipse_polygon_2d")
    ring = load_records("generation_2d")
    assert convex.keys() == SHARED_GENERATION | CONVEX_ADDITIONAL
    assert ring.keys() == SHARED_GENERATION | ANNULUS_ADDITIONAL
    a, b = (load_outputs(stem) for stem in ("generation_ellipse_polygon_2d", "generation_2d"))
    assert torch.equal(a["gaussian_starts"], b["gaussian_starts"])
    assert not torch.equal(a["target"], b["target"])
    for records in (convex, ring):
        guide = records["Guided Flow (3.3.4.1)"]
        smc = records["SMC Particle Search (3.3.4.4)"]
        baseline = records["Unconstrained Flow"]
        for row in (guide, smc):
            assert row["train_seconds"] == baseline["train_seconds"]
            assert row["spec"]["guarantee_basis"] == "empirical"
            assert row["spec"]["required_oracles"] == ["residual"]
            assert row["extra"]["prior"] == baseline["extra"]["prior"] == "standard Gaussian"
            assert row["extra"]["euler_steps"] == 35
        assert guide["extra"]["guidance_scale"] == 3.0
        assert guide["oracle_calls_per_sample"] == 35
        assert smc["extra"]["particles_per_output"] == 6
        assert smc["extra"]["resample_every"] == 7
        assert smc["extra"]["smc_beta"] == 15.0
        assert smc["extra"]["smc_seed"] == 42
        assert smc["oracle_calls_per_sample"] == 30


@pytest.mark.parametrize("domain, extra", [("ellipse-polygon", CONVEX_ADDITIONAL), ("annulus", ANNULUS_ADDITIONAL)])
def test_generation_runner_executes_all_shared_methods(domain, extra, tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(RESULTS.parent / "benchmarks"))
    import bench_generation_2d as bench

    train = bench.train_flow
    fits = []
    def short_fit(data, prior, **kwargs):
        model, seconds = train(data, prior, steps=1, batch_size=8, **kwargs)
        fits.append((data, prior, model))
        return model, seconds
    monkeypatch.setattr(bench, "train_flow", short_fit)
    sampled = []
    sample = bench.ReparamFlowSampler.sample
    def capture(self, model, z0):
        sampled.append((model, z0))
        return sample(self, model, z0)
    monkeypatch.setattr(bench.ReparamFlowSampler, "sample", capture)
    schedules = {}
    project = bench.ProjectedFlowSampler.sample
    def capture_schedule(self, model, starts):
        schedules[self.project_every] = (model, starts)
        return project(self, model, starts)
    monkeypatch.setattr(bench.ProjectedFlowSampler, "sample", capture_schedule)
    monkeypatch.setattr(bench, "RESULTS", tmp_path)
    rows = bench.run_benchmark(n_eval=8, n_steps=2, domain=domain)
    assert {row.method for row in rows} == SHARED_GENERATION | extra
    # Trace the model actually used for latent inference back to its training targets.
    ambient, gaussian, base = fits[0]
    assert schedules.keys() == {1, 5}
    assert schedules[1][0] is schedules[5][0] is base
    assert schedules[1][1] is schedules[5][1]
    torch.testing.assert_close(schedules[5][1], gaussian(8, 42 + 99), rtol=0, atol=0)
    periodic = next(row for row in rows if row.method == "Projection every 5 steps (3.3.4.2)")
    assert periodic.oracle_calls_per_sample == 1  # Two steps: still project at the endpoint.
    latent_fits = [(z, prior) for z, prior, model in fits if model is sampled[0][0]]
    assert len(latent_fits) == 1 and sampled[0][0] is not base
    z, prior = latent_fits[0]
    constraint, _ = bench.make_domain(domain)
    coords = InteriorGaugeMap(constraint) if domain == "ellipse-polygon" else bench.AnnulusPolarMap(constraint)
    torch.testing.assert_close(z, coords.encode(ambient), rtol=0, atol=1e-12)
    assert prior is gaussian
    for model, z0 in sampled:
        assert model is sampled[0][0] and torch.equal(z0, gaussian(8, 42 + 99))


def test_gauge_roundtrips_before_flow_training(monkeypatch):
    monkeypatch.syspath_prepend(str(RESULTS.parent / "benchmarks"))
    from _domains import make_domain, sample_convex_target
    constraint, _ = make_domain("ellipse-polygon")
    coords = InteriorGaugeMap(constraint)
    z = torch.tensor([[0., 0.], [0.3, 0.7], [-2., 1.5], [1.e-9, 0.]], dtype=torch.float64)
    torch.testing.assert_close(coords.encode(coords.decode(z)), z, rtol=0, atol=1e-12)
    y = sample_convex_target(constraint, 2400, 42, z.dtype)
    torch.testing.assert_close(coords.decode(coords.encode(y)), y, rtol=0, atol=1e-12)
    direction = torch.tensor([[1., 0.]], dtype=z.dtype)
    boundary = direction * constraint.boundary_distance(direction)
    for invalid in (boundary, 1.1 * boundary, float("nan") * boundary):
        with pytest.raises(ValueError, match="strictly interior"):
            coords.encode(invalid)


def test_polar_head_backpropagates_ambient_error_for_boundary_labels():
    head = AnnulusPolarHead(Annulus())
    z = torch.tensor([[-.3, .4], [.6, -.2]], dtype=torch.float64, requires_grad=True)
    y = head(z).y
    radii = torch.linalg.vector_norm(y, dim=-1)
    assert ((radii > 1) & (radii < 2)).all()
    (y - z.new_tensor([[1., 0.], [0., 2.]])).square().mean().backward()
    assert z.grad.isfinite().all() and (z.grad.abs() > 0).all()


@pytest.mark.parametrize("domain", ["ellipse-polygon", "annulus"])
def test_playback_matches_benchmark_outputs(domain, monkeypatch):
    monkeypatch.syspath_prepend(str(RESULTS.parent / "benchmarks"))
    from _domains import make_domain

    layout = json.loads((RESULTS.parent / "benchmarks/plot_layout.json").read_text())
    frames = json.loads((RESULTS.parents[1] / "web/assets/benchmark-frames.json").read_text())[domain]
    limits = json.loads((RESULTS / "panel_viewports.json").read_text())
    constraint, geometry = make_domain(domain)
    for task, config in layout.items():
        key, study = next((k, s) for k, s in config["studies"].items() if s["domain"] == domain)
        blob, rows = load_outputs(study["stem"]), load_records(study["stem"])
        assert blob["constraint"] == geometry
        labels = {slug: name for slug, name, *_ in config["matched"] + config["other"]}
        methods = {k: labels[v] for k, v in config["playback"].items() if labels[v] in rows}
        limit = limits[key]["limit"]
        if task == "generation":
            assert frames["runs"].keys() == methods.keys()
            for k, run in frames["runs"].items():
                points = blob["samples"][methods[k]]
                assert run["endpoint"] == points.tolist()
                row = rows[methods[k]]
                assert run["w"] == round(row["utility_metrics"]["sliced_w2"], 4)
                passed = constraint.is_feasible(points, tol=blob["tol"])
                assert run["n"][-1] == int(passed.sum())
                bits = zlib.decompress(base64.b64decode(run["ok"]))[-len(points) // 8:]
                assert [bool(bits[j // 8] & (1 << (j % 8))) for j in range(len(points))] == passed.tolist()
                outside = (points.abs().amax(1) > limit).sum().item()
                assert outside == limits[key]["off_frame"][config["playback"][k]]
            continue

        preds = blob["predictions"]
        raw, row = preds[methods["raw"]], rows[methods["descent"]]
        assert row["train_seconds"] == rows[methods["raw"]]["train_seconds"]
        assert row["spec"]["backward_mode"] == "none_posthoc"
        assert row["extra"]["repair_steps"] == 12 and row["extra"]["repair_step_size"] == 0.8
        step = UnrolledRepairLayer(constraint, steps=1, step_size=0.8, tol=blob["tol"])
        states = [raw]
        with torch.no_grad():
            for _ in range(12):
                states.append(step(states[-1]).y)
        torch.testing.assert_close(states[-1], preds[methods["descent"]], atol=1e-12, rtol=0)
        assert raw.abs().max().item() < limit
        for item in frames["items"]:
            i = item["id"] - 1
            assert item["target"] == blob["y_true"][i].tolist()
            assert bool(item["paths"]) == bool(constraint.residual(raw)[i] > blob["tol"])
            for k, point in item["direct"].items():
                assert point[:2] == preds[methods[k]][i].tolist()
            for k, path in item["paths"].items():
                expected = states if k == "descent" else [raw, preds[methods[k]]]
                torch.testing.assert_close(
                    torch.tensor([p[:2] for p in path], dtype=torch.float64),
                    torch.stack([s[i] for s in expected]), rtol=0, atol=1e-12,
                )


def test_radial_repair_reuses_saved_convex_predictor():
    stem = "prediction_ellipse_polygon_2d"
    blob, rows = load_outputs(stem), load_records(stem)
    geometry = {k: v for k, v in blob["constraint"].items() if k != "type"}
    raw = blob["predictions"]["Unconstrained MLP"]
    name = "Radial Repair (2.4.3)"
    torch.testing.assert_close(blob["predictions"][name], RadialRepairPostProcess(PlanarConvexSet(**geometry))(raw).y,
                               rtol=0, atol=1e-12)
    assert rows[name]["train_seconds"] == rows["Unconstrained MLP"]["train_seconds"]


@pytest.mark.parametrize("stem,param", [("generation_ellipse_polygon_2d", "Gauge Param. Flow (3.3.3)"),
                                        ("generation_2d", "Polar Param. Flow (3.3.3)")])
def test_generation_prior_coordinates_and_roundtrip(stem, param):
    for method, row in load_records(stem).items():
        extra = row["extra"]
        assert extra["prior_space"] == ("latent" if method == param else "ambient")
        if method == param:
            assert extra["prior"] == "standard Gaussian" and extra["train_roundtrip_max_abs"] <= 1e-12
