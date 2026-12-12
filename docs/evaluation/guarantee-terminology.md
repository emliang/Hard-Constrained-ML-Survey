# Guarantee Terminology

[Home](../../README.md) · [Docs Index](../index.md) · [How to Read a Claim](../reader-guide/how-to-read-a-hard-constraint-claim.md)

These are different kinds of evidence. Identify the output, domain and assumptions covered by each claim.

| Guarantee basis | Meaning |
|---|---|
| **By construction** | The architecture or parameterization only produces feasible outputs under stated assumptions. |
| **Certified / verified** | A certificate or formal verifier covers a specified input or output domain. |
| **Solver tolerance** | Check the returned solution against the original constraints at the stated tolerance. Include failed solves. |
| **Finite-step** | A bound applies after a specified number of steps. Compare it with the required tolerance at the actual stopping point. |
| **Convergence / asymptotic** | The result describes a limit. A finite run can stop with residual violations. |
| **Probabilistic** | Specify the randomness behind the guarantee. Algorithmic success probability differs from the risk allowed by a chance constraint. |
| **Empirical** | The claim is supported by observed violation rates or residuals on evaluated test sets only. |
