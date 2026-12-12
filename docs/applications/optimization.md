
<a name="optimization-applications"></a>
# AI for Optimization and Control

[Home](../../README.md) · [Docs Index](../index.md) · [Applications Paper List](../papers/applications.md)

**Optimal power flow.** A low-cost dispatch can still overload a line. For direct use, check power balance and operating limits on the decoded dispatch. For a warm start, include prediction time and run the solver to the same stopping criterion as a cold start.

**Trajectory planning and control.** Training can constrain policy updates. A planner checks a proposed path, while an online filter checks the action at the state actually reached. A barrier inequality implies closed-loop safety only under the assumed dynamics and barrier conditions.

- Match the network model, operating cases and uncertainty assumptions before comparing dispatch costs.
- Report plan feasibility, action violations and missed deadlines separately. Compare closed-loop performance under the same disturbances and control period.
