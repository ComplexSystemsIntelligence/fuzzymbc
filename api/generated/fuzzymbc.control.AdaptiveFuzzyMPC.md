> Fuzzy MPC with recursive, constrained adaptation of the rule consequents (book Section 5.9).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.AdaptiveFuzzyMPC.html

# fuzzymbc.control.AdaptiveFuzzyMPC

classfuzzymbc.control.AdaptiveFuzzyMPC(*model*, *forgetting=0.99*, *P0=1.0*, *constraints=None*, *estimation='global'*, *max_trace='auto'*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/inverse.html#AdaptiveFuzzyMPC)

Bases: [`FuzzyMPC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)

Fuzzy MPC with recursive, constrained adaptation of the rule consequents (book Section 5.9).

After every sample the consequents of the TS model inside the [`FuzzyNARX`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.FuzzyNARX.html#fuzzymbc.dynamic.FuzzyNARX) model are updated by recursive least squares with forgetting (global or local objective) and, when `constraints` are given, projected onto them with the RLS covariance ([`project_onto_constraints()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.project_onto_constraints.html#fuzzymbc.identify.project_onto_constraints)), so that the adapted model keeps the prior knowledge (stability, gains, …).

Parameters:

**forgetting**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Forgetting factor $\lambda\le1$.

**P0**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Initial covariance scale.

**max_trace**[`float`](https://docs.python.org/3/builtins/functions.html#float), “auto” or [`None`](https://docs.python.org/3/builtins/constants.html#None)

The forgetting stops while the trace of the RLS covariance exceeds this limit, so the estimator does not wind up in steady operation. `"auto"`: ten times the initial trace; `None`: no protection.

**constraints**`LinearConstraints`, `optional`

**estimation**{“global”, “local”}

## Examples using `fuzzymbc.control.AdaptiveFuzzyMPC`

!

[Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/13_adaptive_control/plot_01_adaptive_grey_box_mpc.html)

Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)
