
<a name="constrained-synthesis"></a>
# Evaluating Generated Content

[Home](../../README.md) · [Docs Index](../index.md) · [Applications Paper List](../papers/applications.md)

**Formal validity and task correctness.** Parsing a program checks syntax. Type checking enforces additional rules. Functional tests assess what the program does. A prefix can still admit a valid continuation when the decoder reaches its length limit.

**Reliability of learned evaluators.** A constraint on the expected score allows individual violations. A filter can miss violations and reject useful responses, so check completed outputs independently.

- Count incomplete outputs under a common length limit. Report validity and task success separately.
- Compare missed violations, false rejections and coverage across prompt types.
