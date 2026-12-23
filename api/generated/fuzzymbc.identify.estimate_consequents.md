> Least-squares (or quadratic-programming) estimate of the consequents. Normalized firing strengths. Extended regressors; a zero-order model uses a single column of ones.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.estimate_consequents.html

# fuzzymbc.identify.estimate_consequents

fuzzymbc.identify.estimate_consequents(*B*, *Xe*, *Y*, *estimation='global'*, *local_weight=0.5*, *constraints=None*, *ridge=0.0*, *return_info=False*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/consequents.html#estimate_consequents)

Least-squares (or quadratic-programming) estimate of the consequents.

Parameters:

**B**(`N`, `c`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Normalized firing strengths.

**Xe**(`N`, p+1) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Extended regressors; a zero-order model uses a single column of ones.

**Y**(N,) `or` (`N`, `q`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Targets; with `q>1` outputs the problem decouples per output.

**constraints**[`LinearConstraints`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.LinearConstraints.html#fuzzymbc.identify.LinearConstraints) or [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``them`, `optional`

Linear constraints on the rule-major parameter vector of one output (a list gives one set per output). With constraints the estimate is the solution of the quadratic program of the book (Section 4.2.4).

**ridge**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Tikhonov regularization $\rho\|\boldsymbol\theta\|^2$ (keeps rules that receive no data well defined).

Returns:

**theta**(`c`, p+1, `q`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
