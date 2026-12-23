> Monotonicity of a zero-order grid-type TS model (book Example 4.8). For a grid of n_sets = (m1, m2,...) rules with singleton consequents (rule order as in RuleAntecedent, the first variable changing slowest) neighbouring…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.grid_monotonicity.html

# fuzzymbc.identify.grid_monotonicity

fuzzymbc.identify.grid_monotonicity(*n_sets*, *min_step=0.0*, *increasing=True*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/constraints.html#grid_monotonicity)

Monotonicity of a zero-order grid-type TS model (book Example 4.8).

For a grid of `n_sets=(m1,m2,...)` rules with singleton consequents (rule order as in [`RuleAntecedent`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.RuleAntecedent.html#fuzzymbc.membership.RuleAntecedent), the first variable changing slowest) neighbouring consequents must increase by at least `min_step` along every axis (`increasing[j]=False` reverses axis `j`).
