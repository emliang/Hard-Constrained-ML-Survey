
# Common Failure Modes

[Home](../../README.md) · [Docs Index](../index.md) · [Reporting Dimensions](../evaluation/reporting-dimensions.md)

Check what the method returns, how well it performs, what it costs and which assumptions it needs.

## Treating penalties as guarantees

A penalty can reduce violations without proving that all outputs are feasible. Look for residuals, violation rates, or an additional certificate.

<a name="reporting-validity-without-utility"></a>
## Reporting validity without output quality

A filter can return only valid samples while rejecting most attempts or removing whole families of solutions. Compare coverage and quality at the same budget.

## Hiding solver dependence

If feasibility depends on a projection, repair, or downstream solver, the paper should report tolerance, termination, runtime, and failure cases.

## Ignoring numerical tolerance

Equality and inequality residuals depend on tolerance choices. A useful comparison states the tolerance and reports both maximum and average residuals.

## Overgeneralizing the constraint class

Some methods work for boxes or affine sets; others require convexity, smooth boundaries, a valid homeomorphism, or an oracle. The claimed scope should match the method assumptions.

## Confusing training-time safety with output feasibility

Safe training updates, constrained losses, and verified output inclusion are different claims. They may be related, but they should not be merged without evidence.
