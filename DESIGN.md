# fuzzymbc design notes

## Notation (book and code)

| Symbol | Meaning | Code |
|---|---|---|
| $\mathbf{x}(k)$ | regressor vector $[y(k-1),\dots,y(k-n_a),u(k-n_k),\dots]$ | `make_regressors`, `FuzzyNARX.regressor` |
| $\beta_i(\mathbf{x})$ | normalized firing strength of rule $i$ | `firing_strengths(X)`, shape `(n_samples, n_rules)` |
| $\boldsymbol\theta_i = [\mathbf{a}_i^T, b_i]^T$ | consequent parameters of rule $i$ | `coef_[i]`, `intercept_[i]` |
| $\mathbf{A}_i, \mathbf{B}_i$ | local ARX matrices | `local_arx(i)`, `ARXModel.A`, `ARXModel.B` |
| $\mathbf{G}\boldsymbol\theta \le \mathbf{h}$ | prior-knowledge constraints | `LinearConstraints(A, b, Aeq, beq)` |
| $H_{p1}, H_{p2}, H_c, \lambda$ | prediction and control horizons, move suppression | `hp1`, `hp2`, `hc`, `lam` |

Index $i$ runs over rules, $k$ over time instants; formulas write $\boldsymbol\Theta$ as rules × parameters
and the code keeps the same orientation.

## Estimators

* Static fuzzy models (`TSModel`, `MMFModel`) and dynamic models (`FuzzyNARX`, `HFCM`,
  `FuzzyHammerstein`, `EvolvingTS`, `GradientTSK`) are scikit-learn estimators: parameters in
  `__init__` only, fitted attributes end with `_`, `fit` returns `self`, `get_params`/`clone` work.
* Dynamic models are fitted as `fit(u, y)`; `predict` is one-step ahead, `simulate` is the
  free-run (parallel) prediction, `forecast(y_hist, u_hist, u_future)` is what the controllers call.
* Static models offer `linearize` (Taylor or LPV), dynamic models `local_arx_at`; where defined, `steady_state`
  and `steady_state_gain`; controllers rely only on these methods.

## Controllers

* `Controller.reset(y0, u0)` and `Controller.step(r, y, d=None) -> u`; `simulate_closed_loop` runs any
  controller against any `Process` and returns a `ClosedLoopResult` (ISE, IAE, MSE, total variation).
* Quadratic programs go through `fuzzymbc._qp.solve_qp` (OSQP); LMIs through CVXPY (optional extra `lmi`).

## Processes and data

* Simulators implement `step`, `simulate`, `steady_state` and `to_control()` (python-control).
* Data sets say whether they are measured (`Dataset.measured`); figures of simulated data carry a tag.

## Examples

Every example script (a) reproduces or extends one example of the book, (b) prints the numbers the
book quotes and stores them in a `RESULTS` dictionary, (c) marks the code quoted in the book with
`# [snippet:tag]` … `# [/snippet:tag]`, (d) uses the palette of `fuzzymbc.plotting`, and (e) runs in a
few minutes at most.
