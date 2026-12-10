
# Constraint Families

[Home](../../README.md) · [Docs Index](../index.md) · [Taxonomy Overview](overview.md)

The repository tracks constraints at a level useful for comparing methods rather than deriving every mathematical detail.

## Continuous constraints

- Boxes and bounds
- Affine equality or inequality constraints
- Cones and semidefinite constraints
- General convex sets with an available projection, residual, or boundary operation
- Nonlinear equalities and inequalities
- Manifolds and orthogonality constraints on the returned output

## Discrete or symbolic constraints

- Cardinality and sparsity constraints
- Logical constraints
- Grammar and automata constraints
- Integer or mixed-integer constraints

## Additional requirements

- Governing equations, including discretized differential relations, boundary data, and conservation laws
- Chance, robust, and distribution-level requirements

These can accompany continuous or discrete constraints. An application does not change the mathematical scope of the method, and a distribution-level requirement need not hold for every sample.

## Instance-dependent constraints

Some methods target feasible sets that change with an input, conditioning variable, design context, or sampling state. These require separate reporting because the oracle, projection, map, or certificate may be valid only under instance-specific assumptions.
