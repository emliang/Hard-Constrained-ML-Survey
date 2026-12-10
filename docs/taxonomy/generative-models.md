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

Within diffusion and flow sampling, **guidance and control** steer updates; **proposal restriction and correction** exclude or modify candidates; **candidate search and particle sampling** compare or reweight continuations. These operations can act on continuous or discrete outputs.

Compare validity together with quality, diversity, coverage, and total cost per valid sample. See [the numbered paper tables](../papers/generation.md).

## Numbered Sections

- [5.1 Direct Generation](../papers/generation.md#51-direct-generation)
- [5.2 Autoregressive Generation](../papers/generation.md#52-autoregressive-generation)
- [5.3 Diffusion and Flow-Based Generation](../papers/generation.md#53-diffusion-and-flow-based-generation)
  - [5.3.1 Training-Based Methods](../papers/generation.md#531-training-based-methods)
  - [5.3.2 Geometry-Aware Sampling](../papers/generation.md#532-geometry-aware-sampling)
  - [5.3.3 Constraint Parameterization](../papers/generation.md#533-constraint-parameterization)
  - [5.3.4 Guidance, Correction, and Search](../papers/generation.md#534-guidance-correction-and-search)
- [5.4 Hybrid Generation Pipelines](../papers/generation.md#54-hybrid-generation-pipelines)
