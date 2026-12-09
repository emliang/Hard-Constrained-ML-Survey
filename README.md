# Awesome Hard-Constrained Machine Learning

Browse **394 papers on hard-constrained machine learning**, where predictions and generated samples must satisfy physical, geometric, or symbolic constraints. Start with [prediction](docs/papers/prediction.md) for decisions given an input, [generation](docs/papers/generation.md) for feasible samples, or read the [interactive visual guide](https://emliang.github.io/blog/hard-constrained-machine-learning/).

[![Awesome](https://awesome.re/badge.svg)](https://awesome.re) <!-- AUTO:PREPRINT_STATUS -->**Survey preprint available soon.**<!-- /AUTO:PREPRINT_STATUS --> Explore the [project portal & interactive Paper Explorer](https://emliang.github.io/Hard-Constrained-ML-Survey/) or open an [issue for missing papers](https://github.com/emliang/Hard-Constrained-ML-Survey/issues).

## Browse Papers

| What are you looking for? | Paper list |
| --- | --- |
| Surveys on constrained optimization and physics-informed learning | **[1. Related Surveys](docs/papers/surveys.md)** · 21 papers |
| Find a feasible decision for a given input | **[2. Hard-Constrained Prediction](docs/papers/prediction.md)** · 158 papers |
| Generate samples that satisfy constraints | **[3. Hard-Constrained Generation](docs/papers/generation.md)** · 186 papers |
| Explore optimization, control, and scientific discovery | **[4. Applications and Evaluation](docs/papers/applications.md)** · 46 papers |

Papers can appear in more than one list.

### [2. Hard-Constrained Prediction](docs/papers/prediction.md)

The shaded area shows the feasible decisions for a given input: within the disk and on or below the line. The diamond marks the final decision.

<picture>
  <source media="(max-width: 560px)" srcset="figures/prediction-map-mobile.svg">
  <img src="figures/prediction-map.svg" alt="In the y1–y2 plane, a diagonal line cuts a cap off a disk. The shaded part satisfies both constraints, and the diamond marks the final decision.">
</picture>

Selected topics: [training-based approaches](docs/papers/prediction.md#21-training-based-approaches) · [differentiable optimization layers](docs/papers/prediction.md#223-optimization-based-layers) · [constraint parameterization](docs/papers/prediction.md#23-constraint-parameterization) · [feasibility projection](docs/papers/prediction.md#242-projection-based-correction) · [hybrid pipelines](docs/papers/prediction.md#25-hybrid-pipelines).

### [3. Hard-Constrained Generation](docs/papers/generation.md)

Each dot is one sample generated under the same condition. Samples can cluster within the ring, but none may fall in the hole or beyond the outer circle.

<picture>
  <source media="(max-width: 560px)" srcset="figures/generation-law-mobile.svg">
  <img src="figures/generation-law.svg" alt="In the x1–x2 plane, samples cluster along the upper-left arc of a shaded ring. The hole and the area beyond the outer circle are not allowed.">
</picture>

Browse methods: [direct generation](docs/papers/generation.md#31-direct-generation) · [autoregressive decoding](docs/papers/generation.md#32-autoregressive-generation) · [diffusion and flow models](docs/papers/generation.md#33-diffusion-and-flow-based-generation), including [constraint parameterization](docs/papers/generation.md#333-constraint-parameterization) and [grammar-constrained discrete diffusion decoding](docs/papers/generation.md#3343-discrete-guidance-decoding-and-repair) · [hybrid generation pipelines](docs/papers/generation.md#34-hybrid-generation-pipelines).

<a name="applications"></a>

### [4. Applications and Evaluation](docs/papers/applications.md)

Find papers on [optimal power flow](docs/papers/applications.md#411-optimal-power-flow), [trajectory optimization](docs/papers/applications.md#412-trajectory-optimization), [physics-informed learning](docs/papers/applications.md#421-physics-informed-learning), [molecular and material design](docs/papers/applications.md#422-molecular-and-material-design), and [structured and evaluator-guided generation](docs/papers/applications.md#43-structured-and-evaluator-guided-generation).

<a href="docs/papers/applications.md">
<picture>
  <source media="(max-width: 560px)" srcset="figures/applications-mobile.svg">
  <img src="figures/applications.svg" alt="Five application areas covered in Section 4: Optimal Power Flow, Trajectory Optimization, Physics-Informed Learning, Molecular and Material Design, and Structured and Evaluator-Guided Generation.">
</picture>
</a>

## Resources

- **Interactive**: [Visual guide (blog)](https://emliang.github.io/blog/hard-constrained-machine-learning/) · [Project portal & Paper Explorer](https://emliang.github.io/Hard-Constrained-ML-Survey/)
- **Data**: [Paper index (CSV)](data/papers.csv) · [Papers by year (CSV)](data/method_timeline.csv) · [Bibliography (BibTeX)](data/references.bib) · [Data notes](data/README.md) · [Figures](figures/README.md)
- **Code**: [`hcml` minimal PyTorch package & 2D benchmarks](code/README.md)
- **Reading guides**: [All documentation](docs/index.md) · [Start here](docs/start-here.md) · [Choosing a method family](docs/reader-guide/which-method-family.md) · [How to read a feasibility guarantee](docs/reader-guide/how-to-read-a-hard-constraint-claim.md) · [Core mechanism formulas](docs/reference/core-mechanisms.md)

<a name="the-geometry-of-hard-constraints"></a>
<details>
<summary>Background: the geometry of hard constraints</summary>

<picture>
  <source media="(max-width: 560px)" srcset="figures/classification-overview-mobile.svg">
  <img src="figures/classification-overview.svg" alt="An equality defines a saddle surface, two inequalities define a ring with an excluded center, and three binary coordinates allow just the eight cube vertices.">
</picture>

These are examples of feasible sets, not model families. On the binary cube, the dashed edges are guides: only the vertices are admissible.

</details>

<details>
<summary>Guarantee terminology and evaluation</summary>

- [Guarantee terminology](docs/evaluation/guarantee-terminology.md)
- [Reporting dimensions](docs/evaluation/reporting-dimensions.md)
- [Common failure modes](docs/reader-guide/common-failure-modes.md)

<picture>
  <source media="(max-width: 560px)" srcset="figures/evaluation-dimensions-mobile.svg">
  <img src="figures/evaluation-dimensions.svg" alt="Four evaluation dimensions: constraint satisfaction, output utility, training and inference cost, and scope and assumptions.">
</picture>

</details>

## Next Steps

- [x] Add minimal implementations or pseudocode for explicit comparison ([`hcml`](code/README.md)).
- [x] Add representative formulas for each method ([core mechanism formulas](docs/reference/core-mechanisms.md)).
- [ ] Keep paper coverage and publication metadata updated.

## Contributing

Missing a paper or found a correction? Open an [issue](https://github.com/emliang/Hard-Constrained-ML-Survey/issues) or pull request with the paper link, category, and distinguishing keywords. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Citation

<!-- AUTO:CITATION -->
The survey citation will be added when the preprint is available.

<details>
<summary>Repository BibTeX</summary>

```bibtex
@misc{HardConstrainedMLSurveyRepo,
  title = {Awesome Hard-Constrained Machine Learning},
  author = {Liang, Enming and Chen, Minghua},
  year = {2026},
  howpublished = {GitHub repository},
  url = {https://github.com/emliang/Hard-Constrained-ML-Survey}
}
```

</details>
<!-- /AUTO:CITATION -->
