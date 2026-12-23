> Analysis of fuzzy models: steady states, local stability, Lyapunov/PDC LMIs, interpretability. Rule poles, operating-point analysis, common Lyapunov functions and PDC gains by LMIs.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/analysis.html

# `fuzzymbc.analysis`

Analysis of fuzzy models: steady states, local stability, Lyapunov/PDC LMIs, interpretability.

Rule poles, operating-point analysis, common Lyapunov functions and PDC gains by LMIs.

## Functions

| [`rule_poles`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.rule_poles.html#fuzzymbc.analysis.rule_poles)(narx) | Poles and static gains of the local ARX models of every rule of a [`FuzzyNARX`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.FuzzyNARX.html#fuzzymbc.dynamic.FuzzyNARX)model. |
|---|---|
| [`operating_point_analysis`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.operating_point_analysis.html#fuzzymbc.analysis.operating_point_analysis)(narx, us_grid[, ...]) | Steady state, steady-state gain and local poles (LPV and Taylor) along a grid of steady-state inputs. |
| [`common_lyapunov`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.common_lyapunov.html#fuzzymbc.analysis.common_lyapunov)(A_list[, margin, solver]) | Common quadratic Lyapunov matrix of discrete-time local models, or `None` if the LMIs are infeasible. |
| [`pdc_gains`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_gains.html#fuzzymbc.analysis.pdc_gains)(A_list, B_list[, decay, margin, ...]) | PDC state-feedback gains `K_i` (`u=-sumh_iK_ix`) and the Lyapunov matrix `P`. |
| [`pdc_certificate`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_certificate.html#fuzzymbc.analysis.pdc_certificate)(A_list, B_list, K, P[, ...]) | A posteriori check of a PDC design in the original variables. |
