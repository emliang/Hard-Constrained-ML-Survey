# `hcml`: Minimal PyTorch implementations

Runnable examples accompanying the [Hard-Constrained Machine Learning Survey](../README.md).

## Examples

```bash
cd code
python -m pip install -e .
python examples/prediction_clipped_disk.py
python examples/generation_annulus.py
python examples/convex_nonconvex.py
python examples/annulus_polar.py
```

- [Prediction: clipped disk](examples/prediction_clipped_disk.py). The two
  repairs act on the same candidate. Euclidean projection returns the nearest
  feasible point; radial repair preserves direction from the interior anchor.
  The same script compares the gradients of two backward rules for one projection.
- [Generation: annulus](examples/generation_annulus.py). The two samplers
  start at the same feasible point and use the same velocity. Final projection
  constrains the returned sample only. Projecting every update constrains the
  corrected discrete states. Neither guarantees a target conditional law.
- [Disk vs. annulus](examples/convex_nonconvex.py). Compare the same prediction
  inputs and Euler updates on both sets without training a model.
- [Annulus-only polar coordinates](examples/annulus_polar.py). Run the polar
  prediction head and latent flow sampler without training. The two annulus
  benchmark commands below also run the trained versions. Both polar methods
  are kept as examples, not included in the Code page comparisons.

The examples and reference benchmarks use float64 on CPU. Package
operators generally follow the input dtype and device; casting an input after
rounding it to float32 does not recover lost precision.
Affine projection checks the returned point against the original equations
after casting, and raises on a residual above its absolute tolerance
(`1e-6` by default). Use the constraint's `tol` to state a different tolerance.

## Reference benchmarks

```bash
python benchmarks/bench_prediction_2d.py --domain ellipse-polygon
python benchmarks/bench_prediction_2d.py --domain annulus
python benchmarks/bench_generation_2d.py --domain ellipse-polygon
python benchmarks/bench_generation_2d.py --domain annulus
```

Both scripts also accept `--domain clipped-disk`, `disk`, `ellipse`, and
`polygon`. The Code page shows only `ellipse-polygon` and `annulus`.
The no-argument defaults and original artifact names are unchanged for the
legacy notebook. Each additional case writes its own JSON and saved tensors.

These single-seed toy comparisons are not reproductions of individual papers.
Prediction shares input splits, projected labels, an MLP, and a training
budget within each case. The unconstrained and soft-penalty predictors are
each evaluated with and without the same post-hoc projection. Post-hoc
residual descent takes 12 steps of size 0.8 from the unconstrained MLP
prediction. The unrolled layer uses the same updates during training as
well as inference, so its starting point can differ. The primal-dual
pair likewise shares one trained predictor: dual ascent penalizes mean violation
during training; only the projected variant repairs individual test predictions. The rotated
ellipse-polygon intersection uses a forward-only numerical projector.
Its projection results are checked to tolerance; gauge parameterization
uses a separate boundary-ray oracle. Radial repair reuses the exact same raw
MLP predictions as nearest-point repair but stops along the ray from the
interior anchor. On the annulus the polar prediction head fits decoded points
to the original targets, including boundary labels, using the same MSE.
Both the gauge head and the sigmoid polar head approach their respective
boundaries only as limits in exact arithmetic.

Generation uses two interior target modes in each displayed domain.
All methods in the case share the target training and test draws.
The no-projection, final-only, and every-step runs share the same
unpenalized flow, Gaussian starts, and 35 Euler steps with Guided Flow and
SMC particle search. A third projection schedule repairs every fifth step
and the final state (7 projections instead of 1 or 35). The projected Gaussian
prior skips training and all flow steps: it projects the same starting draws
once to separate endpoint feasibility from learning the target distribution.
Guidance and search do not guarantee feasibility;
the SMC setting uses six particles per output. Gauge Flow (convex set) and
the example-only Polar Flow (annulus) verify a training-data encode/decode
round trip before fitting a separate
flow to encoded targets. Both start from a standard Gaussian in **latent**
coordinates and decode once at the end. Gauge encoding requires strictly
interior targets. The endpoint is feasible; the decoded law is not guaranteed.
The reflected annulus flow instead starts uniformly in the set and constrains
discrete states, not the continuous paths between them.

The feasibility rate is measured on 800 returned outputs at a residual
tolerance of `1e-6`. Inference timings use one PyTorch intra-op CPU thread,
three warmups and the median of 15 full batches, normalized to 1,000 outputs.
There is no training backpropagation; local gradients needed for an inference
update are included. The JSON records in [results/](results/) record the
platform and timing protocol.

The Code page lists common methods first, in the same order on both sets.
MSE, sliced W2, and maximum residual are interpreted within each displayed
case, because targets or residual definitions differ across domains.
Timing is descriptive, not a speed ranking from a single seed.

The [original comparison notebook](notebooks/hcml_2d_visual_comparison.ipynb) covers
clipped-disk prediction and annulus generation. It reads
the saved JSON and tensor outputs by default, and regenerates the plots without
retraining. The Code page uses individual plots so method labels stay readable
at different screen widths. The page and plot script share
[`plot_layout.json`](benchmarks/plot_layout.json): `studies` lists the displayed
scenarios and their result files in reading order; `examples_only` keeps a
method runnable without listing it in the main comparison. After updating
saved benchmark outputs, run `python benchmarks/render_matched_baselines.py`
with Matplotlib installed to refresh the plots without retraining. The
animation uses compressed intermediate states and full-precision Generation
endpoints. If a run changes, record matching trajectories before refreshing
the figures; the plot script will not splice new samples onto an older replay.
Plots share a window within each
set; the page reports the number of outputs outside that window. Numerical
metrics still use every output.

## Package and tests

The `hcml.constraints` geometry and `hcml.functional` operators are separate
from the `hcml.prediction` and `hcml.generation` wrappers. Each wrapper
records which object is feasible and under what assumptions.

```bash
python -m pip install -e ".[dev]"
python -m pytest
```
