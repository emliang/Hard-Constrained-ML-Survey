# `hcml`: Minimal PyTorch implementations

Runnable examples accompanying the [Hard-Constrained Machine Learning Survey](../README.md).

## Examples

```bash
cd code
python -m pip install -e .
python examples/prediction_clipped_disk.py
python examples/generation_annulus.py
```

- [Prediction: clipped disk](examples/prediction_clipped_disk.py). The two
  repairs act on the same candidate. Euclidean projection returns the nearest
  feasible point; radial repair preserves direction from the interior anchor.
- [Generation: annulus](examples/generation_annulus.py). The two samplers
  start at the same feasible point and use the same velocity. Final projection
  constrains the returned sample only. Projecting every update constrains the
  corrected discrete states. Neither guarantees a target conditional law.

Both examples and both reference benchmarks use float64 on CPU. Package
operators generally follow the input dtype and device; casting an input after
rounding it to float32 does not recover lost precision.

## Reference benchmarks

```bash
python benchmarks/bench_prediction_2d.py
python benchmarks/bench_generation_2d.py
```

These single-seed toy comparisons are not reproductions of individual papers.
The feasibility rate is measured on 800 returned outputs at a residual
tolerance of `1e-6`. Inference timings use one PyTorch intra-op CPU thread,
three warmups and the median of 15 full batches, normalized to 1,000 outputs.
There is no training backpropagation; local gradients needed for an inference
update are included. The JSON records in [results/](results/) record the
platform and timing protocol.

The [comparison notebook](notebooks/hcml_2d_visual_comparison.ipynb) reads
the saved JSON and tensor outputs by default, and regenerates the plots without
retraining.

## Package and tests

The `hcml.constraints` geometry and `hcml.functional` operators are separate
from the `hcml.prediction` and `hcml.generation` wrappers. Each wrapper
records which object is feasible and under what assumptions.

```bash
python -m pip install -e ".[dev]"
python -m pytest
```
