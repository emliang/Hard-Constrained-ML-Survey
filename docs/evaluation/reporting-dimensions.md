
# Reporting Dimensions

[Home](../../README.md) · [Docs Index](../index.md) · [Guarantee Terminology](guarantee-terminology.md)

Evaluate the result after all correction, decoding and selection steps.

## 1. Constraint satisfaction

State whether the requirement concerns individual outputs or a distribution. Give tolerances, residuals and the share of outputs with any violation.

<a name="2-output-utility"></a>
## 2. Output quality

Compare prediction error or objective gap on jointly solved cases. For generation, check target fidelity or the diversity and value of retained designs.

<a name="3-training-and-inference-cost"></a>
## 3. Computational cost

Separate training, verification and setup from online latency and memory. Charge rejected samples and failed repairs to the cost per valid output.

<a name="4-scope-and-assumptions"></a>
## 4. Applicability and assumptions

State the constraint geometry and input domain. Identify required solvers, oracles or feasible starting points and any discretization limits.
