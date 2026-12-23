> Fuzzy Hammerstein model with a Ruspini input partition. Cores of the triangular input sets (the knots of f). Orders and dead time of the linear part. Monotonicity of the static characteristic (prior knowledge).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.FuzzyHammerstein.html

# fuzzymbc.dynamic.FuzzyHammerstein

classfuzzymbc.dynamic.FuzzyHammerstein(*cores=None*, *na=1*, *nb=1*, *nk=1*, *method='alternating'*, *monotone='increasing'*, *d_bounds=None*, *n_iter=300*, *tol=1e-12*, *forgetting=1.0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein)

Bases: [`DynamicModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.DynamicModel.html#fuzzymbc.dynamic.DynamicModel), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Fuzzy Hammerstein model with a Ruspini input partition.

Parameters:

**cores**[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)

Cores of the triangular input sets (the knots of $f$).

**na, nb, nk**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Orders and dead time of the linear part.

**method**{“alternating”, “projection”}

**monotone**{“increasing”, “decreasing”, [`None`](https://docs.python.org/3/builtins/constants.html#None)}

Monotonicity of the static characteristic (prior knowledge).

**d_bounds**(`low`, `high`), `optional`

Bounds on the steady-state outputs $d_l$.

**n_iter, tol**[`int`](https://docs.python.org/3/builtins/functions.html#int), [`float`](https://docs.python.org/3/builtins/functions.html#float)

Maximum iterations of the alternating algorithm and the stopping tolerance on the change of the mean squared error (the alternation converges slowly along the scaling direction of $b_j d_l$).

Attributes:

**a_, b_**`arrays`

Linear dynamics (unit static gain).

**d_**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Steady-state outputs at the cores.

Examples

```
>>> import numpy as np
>>> rng = np.random.default_rng(0)
>>> u = rng.uniform(1, 2, 600); v = 3*u**2 - 5*u + 6; y = np.full(600, 5.0)
>>> for k in range(1, 600): y[k] = 0.9*y[k-1] + 0.1*v[k-1]
>>> fh = FuzzyHammerstein(cores=np.linspace(1, 2, 11), na=1, nb=1).fit(u, y)
>>> round(float(fh.a_[0]), 2), np.round(fh.static(np.array([1.0, 1.5, 2.0])), 1).tolist()
(0.9, [4.0, 5.2, 8.0])

```

forecast(*y_hist*, *u_hist*, *u_future*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein.forecast)

Prediction of $y(k+1),\dots,y(k+H)$ from past outputs/inputs (time order, `u_hist[-1]` = u(k-1)).

inverse_static(*v*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein.inverse_static)

Input that gives the (intermediate) value `v`; exact for monotone $f$.

linear_part()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein.linear_part)

The linear dynamics $v\to y$ as an [`ARXModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.ARXModel.html#fuzzymbc.dynamic.ARXModel) (unit gain).

local_arx(*u_op*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein.local_arx)

Local linearization $u\to y$ at the input `u_op`: $b_j f'(u_{op})$.

local_model(*y_hist*, *u_hist*, *u_op*, *H*, *method='taylor'*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein.local_model)

Step response and local ARX model at the input `u_op` (see [`DynamicModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.DynamicModel.html#fuzzymbc.dynamic.DynamicModel)).

predict(*u*, *y*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein.predict)

One-step-ahead prediction.

static(*u*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein.static)

Static characteristic $f(u)$ (the steady-state output).

static_gain(*u*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hammerstein.html#FuzzyHammerstein.static_gain)

Slope $f'(u)$ of the static characteristic.
