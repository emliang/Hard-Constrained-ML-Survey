# Guarantee Terminology

[Home](../../README.md) · [Docs Index](../index.md) · [How to Read a Claim](../reader-guide/how-to-read-a-hard-constraint-claim.md)

The repository separates several meanings of feasibility so claims from different method families are not conflated.

| Guarantee basis | Meaning |
|---|---|
| **By construction** | The architecture or parameterization only produces feasible outputs under stated assumptions. |
| **Solver tolerance** | Feasibility follows from a solver, repair, or projection run to a stated numerical tolerance. |
| **Certified / verified** | A certificate or formal verifier covers a specified input or output domain. |
| **Convergence / asymptotic** | Feasibility is tied to an algorithmic convergence statement under stated regularity assumptions. |
| **Probabilistic** | The claim is probabilistic or distributional over samples or inputs. |
| **Empirical** | The claim is supported by observed violation rates or residuals on evaluated test sets only. |
