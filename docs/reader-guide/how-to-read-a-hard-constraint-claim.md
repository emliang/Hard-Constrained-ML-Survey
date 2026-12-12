
# How to Read a Hard-Constraint Claim

[Home](../../README.md) · [Docs Index](../index.md) · [Guarantee Terminology](../evaluation/guarantee-terminology.md)

Start with what reaches the user. Is it a raw prediction, a corrected decision, a completed sample or a distribution? A guarantee about an intermediate step may not cover that result.

## 1. Identify the enforcement mechanism

Ask where feasibility enters the method.

- Training loss or penalty
- Lagrangian or primal-dual update
- Output repair or projection
- Differentiable optimization layer
- Feasibility-preserving map
- Constrained decoding
- Constrained sampler
- Inference-time guidance
- Verification or model editing

## 2. Identify the guarantee basis

Then ask why the output should be feasible.

| Basis | What to check |
|---|---|
| By construction | Is the map valid, and does it cover the intended feasible set? |
| Solver tolerance | What tolerance, termination rule, and solver failure mode are reported? |
| Certificate | What input/output region is certified, and how tight is the relaxation? |
| Finite-step or asymptotic | Does the analysis cover the actual stopping point or only the limit? |
| Probabilistic | Is the probability over the algorithm's randomness or the uncertainty in the task? |
| Empirical | Are residuals, violation rates, and stress tests reported? |

<a name="3-check-output-utility"></a>
## 3. Check output quality

Judge quality after repair or selection. A completed sample may be valid even when the generator puts too much mass on the boundary. An expected score can conceal individual violations.

Look for:

- prediction error,
- objective gap,
- reward or control performance,
- sample fidelity and diversity,
- downstream success,
- application-specific utility.

<a name="4-check-enforcement-cost"></a>
## 4. Check computational cost

Separate reusable setup and training from the work needed to return one valid output.

Report or look for:

- extra loss terms or dual updates,
- verifier or solver calls,
- projection or repair iterations,
- sampler steps, rejected candidates and failed corrections,
- decoding overhead,
- memory use,
- latency under deployment conditions.

<a name="5-check-scope"></a>
## 5. Check applicability and assumptions

A hard-constraint claim may apply only under a specific geometry, bounded input region, oracle, discretization, or solver condition.

Can you supply the projection, feasible starting point or certificate for each new instance? Check which parts must be recomputed when the constraints change.
