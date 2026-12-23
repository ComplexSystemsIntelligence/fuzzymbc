> PDC state-feedback gains K_i (u = -sum h_i K_i x) and the Lyapunov matrix P. With small_gains the LMIs are solved with the objective Σ_i|mathbf M_i|_F (and mathbf Xsucceqmathbf I), (and mathbf Xsucceqmathbf I): it keeps the…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_gains.html

# fuzzymbc.analysis.pdc_gains

fuzzymbc.analysis.pdc_gains(*A_list*, *B_list*, *decay=1.0*, *margin=1e-06*, *small_gains=True*, *solver=None*, *return_info=False*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/analysis/lmi.html#pdc_gains)

PDC state-feedback gains `K_i` (`u=-sumh_iK_ix`) and the Lyapunov matrix `P`.

With `small_gains` the LMIs are solved with the objective $\sum_i\|\mathbf M_i\|_F$ (and $\mathbf X\succeq\mathbf I$), (and $\mathbf X\succeq\mathbf I$): it keeps the auxiliary matrices $\mathbf M_i=\mathbf K_i\mathbf X$ small, which in practice gives moderate gains, but it is not a minimum-norm criterion on the $\mathbf K_i$ themselves; otherwise any feasible point is returned.

The numerical solution is checked afterwards in the original variables ([`pdc_certificate()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_certificate.html#fuzzymbc.analysis.pdc_certificate)); a solution that fails the check is reported as infeasible. Rules without support in the data should be removed before the design: they add constraints that the closed loop never needs.

Returns `(K,P)` with `K` of shape `(c,m,n)`, or `(None,None)` when infeasible. With `return_info=True` a third value, the dictionary of [`pdc_certificate()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_certificate.html#fuzzymbc.analysis.pdc_certificate) plus the solver status, is returned.

## Examples using `fuzzymbc.analysis.pdc_gains`

!

[Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/14_stability_pdc/plot_01_pdc_design.html)

Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)
