> min|boldsymbolThetaΔmathbf U+mathbf p-mathbf w|^2_Q+|Δmathbf U|^2_Lambda. Returns the move sequence Δmathbf U (hc * m) and a status string.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.solve_gpc_qp.html

# fuzzymbc.control.solve_gpc_qp

fuzzymbc.control.solve_gpc_qp(*Theta*, *p*, *w*, *Qdiag*, *Ldiag*, *u_prev*, *hc*, *u_min=None*, *u_max=None*, *du_max=None*, *y_min=None*, *y_max=None*, *x0=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/mpc.html#solve_gpc_qp)

Solve one GPC step.

$\min\|\boldsymbol\Theta\Delta\mathbf U+\mathbf p-\mathbf w\|^2_Q+\|\Delta\mathbf U\|^2_\Lambda$.

Returns the move sequence $\Delta\mathbf U$ (`hc*m`) and a status string.
