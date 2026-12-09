# `hcml` — Minimal PyTorch Primitives for Hard-Constrained ML

Reference implementations and standardized 4-axis benchmarks accompanying the [Hard-Constrained Machine Learning Survey](../README.md).

## Design Goals

- **Minimal core**: pure PyTorch (`torch >= 2.0`), zero heavy solver dependencies required to import or train.
- **Orthogonal abstractions**: decouples constraint geometry (`hcml.constraints`), stateless math (`hcml.functional`), prediction/generation mechanisms (`hcml.prediction`, `hcml.generation`), and 4-axis evaluation (`hcml.eval`).
- **Single-file portability**: modules in `src/hcml/functional/` have no framework hooks and can be copied directly into external PyTorch projects.
- **Package-ready**: standard `src/` layout with `pyproject.toml`, ready for editable install now or standalone PyPI extraction later.

## Quickstart

```bash
cd code
pip install -e ".[dev]"
pytest
```

The contract tests and prediction example use float64 inputs on CPU. Affine
equality projection and residuals compute in float64 and require a device
that supports it. The projected output retains the input dtype and device.

### Prediction example (2D Clipped Disk)

```python
import torch
from hcml.constraints import ClippedDisk
from hcml.prediction import DifferentiableProjectionLayer, GaugeParameterization

K = ClippedDisk(radius=1.0, offset=0.55)
layer = DifferentiableProjectionLayer(K, backward_mode="exact_autodiff")
u = torch.randn(32, 2, dtype=torch.float64, requires_grad=True)
out = layer(u)  # out.y satisfies K.residual(out.y) <= 1e-6
```

### Run the 2D Benchmarks & Visual Comparison Notebook

```bash
python benchmarks/bench_prediction_2d.py
python benchmarks/bench_generation_2d.py
```

Primary machine-readable results are written to `results/prediction_2d.json` and `results/generation_2d.json` (with evaluated sample tensors in `results/*_outputs.pt`). Open [notebooks/hcml_2d_visual_comparison.ipynb](notebooks/hcml_2d_visual_comparison.ipynb) to inspect side-by-side 2D feasible-set scatter plots and 4-axis trade-off charts without rerunning training.
