> Identification: consequents, prior-knowledge constraints, structure, evolving and gradient-trained models. Constrained least squares, prior-knowledge constraints, OLS structure selection, evolving TS, gradient-trained TSK.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/identify.html

# `fuzzymbc.identify`

Identification: consequents, prior-knowledge constraints, structure, evolving and gradient-trained models.

Constrained least squares, prior-knowledge constraints, OLS structure selection, evolving TS, gradient-trained TSK.

## Classes

| [`LinearConstraints`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.LinearConstraints.html#fuzzymbc.identify.LinearConstraints)([A, b, Aeq, beq, lb, ub, ...]) | Linear (in)equality constraints on a parameter vector. |
|---|---|
| [`EvolvingTS`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.EvolvingTS.html#fuzzymbc.identify.EvolvingTS)([radius, omega, input_range, ...]) | Evolving Takagi–Sugeno model (eTS) with locally weighted recursive least squares. |
| [`GradientTSK`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.GradientTSK.html#fuzzymbc.identify.GradientTSK)([n_rules, epochs, batch_size, ...]) | First-order TSK model trained by MBGD-RDA. |

## Functions

| [`estimate_consequents`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.estimate_consequents.html#fuzzymbc.identify.estimate_consequents)(B, Xe, Y[, estimation, ...]) | Least-squares (or quadratic-programming) estimate of the consequents. |
|---|---|
| [`regression_matrices`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.regression_matrices.html#fuzzymbc.identify.regression_matrices)(B, Xe, y[, estimation, ...]) | Stacked regression problem $\boldsymbol{\Phi}\boldsymbol{\theta}\approx\mathbf{t}$. |
| [`recursive_least_squares`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.recursive_least_squares.html#fuzzymbc.identify.recursive_least_squares)(Phi, t[, ...]) | Recursive least squares with exponential forgetting. |
| [`project_onto_constraints`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.project_onto_constraints.html#fuzzymbc.identify.project_onto_constraints)(theta, P, constraints) | Project an (R)LS estimate onto a constraint set (MATLAB `consproject`). |
| [`arx_constraints`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.arx_constraints.html#fuzzymbc.identify.arx_constraints)(n_rules, na, nb, *[, ...]) | Constraints on the local ARX models of a SISO dynamic TS model. |
| [`grid_monotonicity`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.grid_monotonicity.html#fuzzymbc.identify.grid_monotonicity)(n_sets[, min_step, increasing]) | Monotonicity of a zero-order grid-type TS model (book Example 4.8). |
| [`bounds_constraints`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.bounds_constraints.html#fuzzymbc.identify.bounds_constraints)(n_params[, lower, upper]) | Simple bounds on all parameters. |
| [`stability_conditions`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.stability_conditions.html#fuzzymbc.identify.stability_conditions)(na[, kind, margin]) | Linear stability conditions $\mathbf{G}\mathbf{a}\le\mathbf{h}$ for an AR polynomial. |
| [`ols_selection`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.ols_selection.html#fuzzymbc.identify.ols_selection)(Phi, y[, n_select, names, tol]) | Forward orthogonal least squares regressor selection (FROLS). |
| [`rule_reduction_ols`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.rule_reduction_ols.html#fuzzymbc.identify.rule_reduction_ols)(model, X, y) | Rank the rules of a fitted [`TSModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.TSModel.html#fuzzymbc.ts.TSModel) by OLS on the weighted regressors. |
| [`select_model_order`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.select_model_order.html#fuzzymbc.identify.select_model_order)(u, y[, max_na, max_nb]) | Clustering-based false-nearest-neighbor model order selection (Feil et al. 2004). |
