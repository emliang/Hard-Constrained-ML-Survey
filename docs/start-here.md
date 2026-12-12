
# Start Here

[Home](../README.md) · [Docs Index](index.md) · [Interactive Visual Guide](https://emliang.github.io/blog/hard-constrained-machine-learning/)

Hard-constrained machine learning asks what requirements a prediction, a generated sample or its distribution must meet before use.

## Prediction, Generation, and Feasibility

A predictor returns a decision for an input. A generator produces samples. Projecting samples onto a boundary can make every sample feasible while putting too much probability on that boundary. For design tasks, the goal may instead be to find distinct, useful candidates within a budget.

Examples include:

- predicted power-flow decisions that must satisfy network limits,
- generated molecules or materials that must satisfy validity rules,
- trajectories that must remain safe,
- text or structured outputs that must obey grammar or logic,
- scientific surrogates that must respect conservation laws or physical bounds.

## The first distinction

A hard-constraint paper can mean several different things.

| Claim type | What it usually means |
|---|---|
| By construction | The model architecture or parameterization only produces feasible outputs under stated assumptions. |
| Solver tolerance | A projection, repair, decoder, or optimizer returns an output satisfying numerical tolerances. |
| Certified | A verifier or certificate covers a specified input/output domain. |
| Finite-step or asymptotic | Check whether the result covers the returned iterate or only a limit. |
| Probabilistic | The method meets a stated requirement with a specified probability over a named source of randomness. |
| Empirical | Experiments show small violations or high validity rates, but no general guarantee is established. |

Separate the requirement from the evidence. A chance constraint limits risk under modeled uncertainty. A randomized algorithm may itself have a probability of meeting that requirement. An observed success rate alone establishes neither.

## The four questions to ask

Every hard-constraint method should be read through four questions.

1. **Constraint satisfaction**: What is guaranteed for the returned output or distribution, and at what tolerance?
2. **Output quality**: After correction or selection, how good are the decisions or samples?
3. **Computational cost**: What does setup cost, and how much work produces one valid result?
4. **Applicability and assumptions**: Which constraints, inputs and required operations does the method support?

## Why mechanism matters

Application names are useful, but they do not tell the whole story. Two optimal-power-flow papers may use very different enforcement mechanisms. A constrained generator and a constrained predictor may both rely on a projection or a feasibility-preserving map.

The survey therefore uses a mechanism-first view: where does the method intervene, and why should the output be feasible?
