> Stacked regression problem Φθapproxt. Normalized firing strengths barβ_ik. Extended consequent regressors (last column ones). parameter vector of length c * (p+1).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.regression_matrices.html

# fuzzymbc.identify.regression_matrices

fuzzymbc.identify.regression_matrices(*B*, *Xe*, *y*, *estimation='global'*, *local_weight=0.5*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/consequents.html#regression_matrices)

Stacked regression problem $\boldsymbol{\Phi}\boldsymbol{\theta}\approx\mathbf{t}$.

Parameters:

**B**(`N`, `c`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Normalized firing strengths $\bar\beta_{ik}$.

**Xe**(`N`, p+1) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Extended consequent regressors (last column ones).

**y**(N,) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Target.

**estimation**{“global”, “local”, “combined”}

Returns:

**Phi, t**`arrays``whose` least-squares `solution``is``the` rule-major

parameter vector of length `c*(p+1)`.
