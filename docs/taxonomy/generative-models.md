# Hard-Constrained Generative Models

[Home](../../README.md) · [Docs Index](../index.md) · [Generation Paper List](../papers/generation.md)

Generative methods produce samples under explicit validity, physical, structural, logical, or design constraints.

## Families

| Family | Core idea | Typical evidence |
|---|---|---|
| Direct generation | Produce a complete candidate using a sample map, with a feasible representation or output-side enforcement. | Map validity, correction accuracy, and coverage. |
| Autoregressive generation | Construct successive elements using prefix, grammar, completion, or search information. | Completed-output validity and fidelity to the intended constrained distribution. |
| Diffusion and flow-based generation | Train and evolve a sampler using geometry, parameterization, guidance, correction, or search. | The property established for the completed sample, including numerical and decoding effects. |
| Hybrid generation pipelines | Combine constrained training, guided or parameterized sampling, and downstream solver or filter stages. | End-to-end validity, quality, and total compute across all pipeline stages. |

Guidance changes sampling preferences; it does not establish feasibility without further evidence or an enforcement operation. General one-step generators are background examples of sample maps.

Compare validity together with quality, diversity, coverage, and total cost per valid sample. See [the numbered paper tables](../papers/generation.md).

## Numbered Sections

- [3.1 Direct Generation](../papers/generation.md#31-direct-generation)
- [3.2 Autoregressive Generation](../papers/generation.md#32-autoregressive-generation)
- [3.3 Diffusion and Flow-Based Generation](../papers/generation.md#33-diffusion-and-flow-based-generation)
  - [3.3.1 Training-Based Methods](../papers/generation.md#331-training-based-methods)
  - [3.3.2 Geometry-Aware Sampling](../papers/generation.md#332-geometry-aware-sampling)
  - [3.3.3 Constraint Parameterization](../papers/generation.md#333-constraint-parameterization)
  - [3.3.4 Guidance, Correction, and Search](../papers/generation.md#334-guidance-correction-and-search)
- [3.4 Hybrid Generation Pipelines](../papers/generation.md#34-hybrid-generation-pipelines)
