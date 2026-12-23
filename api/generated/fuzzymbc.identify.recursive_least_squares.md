> Recursive least squares with exponential forgetting. max_trace protects against wind-up (see rls_update()): "auto" stops the forgetting above ten times the initial trace of P, a number sets the limit, None removes it.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.recursive_least_squares.html

# fuzzymbc.identify.recursive_least_squares

fuzzymbc.identify.recursive_least_squares(*Phi*, *t*, *forgetting=1.0*, *theta0=None*, *P0=100000.0*, *max_trace='auto'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/consequents.html#recursive_least_squares)

Recursive least squares with exponential forgetting.

$$
\boldsymbol\theta_k=\boldsymbol\theta_{k-1}+\frac{\mathbf{P}_{k-1}\boldsymbol\varphi_k
(t_k-\boldsymbol\varphi_k^T\boldsymbol\theta_{k-1})}{\lambda+\boldsymbol\varphi_k^T
\mathbf{P}_{k-1}\boldsymbol\varphi_k},\quad
\mathbf{P}_k=\frac1\lambda\Big(\mathbf{P}_{k-1}-\frac{\mathbf{P}_{k-1}\boldsymbol\varphi_k
\boldsymbol\varphi_k^T\mathbf{P}_{k-1}}{\lambda+\boldsymbol\varphi_k^T\mathbf{P}_{k-1}\boldsymbol\varphi_k}\Big)
$$

`max_trace` protects against wind-up (see `rls_update()`): `"auto"` stops the forgetting above ten times the initial trace of $\mathbf{P}$, a number sets the limit, `None` removes it. With a diffuse start (a large `P0`) the automatic limit is high too; set a number if the regressors may stay constant for long.

Returns:

**theta**(n,) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Final estimate.

**P**(`n`, `n`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Final covariance matrix (needed by [`project_onto_constraints()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.project_onto_constraints.html#fuzzymbc.identify.project_onto_constraints)).

## Examples using `fuzzymbc.identify.recursive_least_squares`

!

[Recursive least squares and forgetting](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_06_recursive_ls.html)

Recursive least squares and forgetting
