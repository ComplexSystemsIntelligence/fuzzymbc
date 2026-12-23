> NARX model with a fuzzy (or any) static regressor. Static model mapping the regressor vector to the next output(s). Output order, input order and dead time (n_k≥1).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.FuzzyNARX.html

# fuzzymbc.dynamic.FuzzyNARX

classfuzzymbc.dynamic.FuzzyNARX(*model=None*, *na=1*, *nb=1*, *nk=1*, *scheduling=None*, *output_names=None*, *input_names=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX)

Bases: [`DynamicModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.DynamicModel.html#fuzzymbc.dynamic.DynamicModel), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

NARX model with a fuzzy (or any) static regressor.

Parameters:

**model**`estimator`

Static model mapping the regressor vector to the next output(s).

**na, nb, nk**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Output order, input order and dead time ($n_k\ge1$).

**scheduling**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) or [`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Regressors used in the rule antecedents, by name (`"y(k-1)"`, `"u(k-1)"`, `"y2(k-1)"`) or index; sets `antecedent_features` of the static model. Default: all regressors.

**output_names, input_names**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Attributes:

**model_**`fitted``static``model`

**regressor_names_**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

**lag_**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Number of initial samples a prediction needs.

Examples

```
>>> import numpy as np
>>> from fuzzymbc import TSModel
>>> rng = np.random.default_rng(0)
>>> u = rng.uniform(0, 1, 400); y = np.zeros(400)
>>> for k in range(1, 400): y[k] = 0.8 * y[k-1] + 0.4 * u[k-1] ** 2
>>> m = FuzzyNARX(TSModel(n_sets=4), na=1, nb=1, scheduling=["u(k-1)"]).fit(u, y)
>>> float(np.abs(m.simulate(u, y[:1]) - y).max()) < 0.02
True

```

fit(*u*, *y*, ***fit_params*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.fit)

Identify the model from input `u` (T, m) and output `y` (T, q) sequences.

forecast(*y_hist*, *u_hist*, *u_future*, *clip=False*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.forecast)

Free-run prediction $\hat{\mathbf y}(k+1),\dots,\hat{\mathbf y}(k+H)$ (the predictor of the MPC).

Parameters:

**y_hist**(`n`, `q`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Past outputs in time order, `y_hist[-1]` is $\mathbf y(k)$.

**u_hist**(`n`, `m`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Past inputs in time order, `u_hist[-1]` is $\mathbf u(k-1)$.

**u_future**(`H`, `m`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Future inputs $\mathbf u(k),\dots,\mathbf u(k+H-1)$.

Returns:

(`H`, `q`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

classmethodfrom_model(*model*, *na*, *nb*, *nk=1*, *n_outputs=1*, *n_inputs=1*, *output_names=None*, *input_names=None*, *y_range=None*, *u_range=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.from_model)

Wrap an already fitted static model (e.g. an expert rule base).

local_arx(*y_past*, *u_past*, *method='lpv'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.local_arx)

Local affine ARX model at the operating point given by past values (newest first).

`method="lpv"` interpolates the rule consequents (local interpretation), `"taylor"` differentiates the whole model (global interpretation); see `fuzzymbc.ts.TSModel.linearize()`.

local_arx_at(*phi*, *method='lpv'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.local_arx_at)

Local affine ARX model at regressor vector `phi`.

local_model(*y_hist*, *u_hist*, *u_op*, *H*, *method='lpv'*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.local_model)

Step response and local ARX model at the current operating point (see [`DynamicModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.DynamicModel.html#fuzzymbc.dynamic.DynamicModel)).

The regressor is formed from the histories (oldest first) with the input $\mathbf u(k)$ held at `u_op`.

predict(*u*, *y*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.predict)

One-step-ahead (series-parallel) prediction; the first `lag_` samples are copied from `y`.

predict_next(*y_past*, *u_past*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.predict_next)

One-step prediction $\hat{\mathbf y}(k)$ from past values (newest first).

regressor(*y_past*, *u_past*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.regressor)

Regressor vector from past values, newest first.

`y_past[0]` is $\mathbf y(k-1)$ and `u_past[0]` is $\mathbf u(k-1)$ (when predicting $\mathbf y(k)$).

score(*u*, *y*, *mode='simulation'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.score)

Variance accounted for (R²) of the free-run simulation or the one-step prediction.

simulate(*u*, *y_init*, *clip=False*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.simulate)

Free-run (parallel) simulation driven by `u` from initial outputs `y_init` (oldest first).

With `clip=True` the simulated output is limited to the range of the identification data (as the book’s Simulink models do).

steady_state(*us*, *y_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.steady_state)

Equilibrium output $\mathbf y_s=f(\mathbf y_s,\dots,\mathbf u_s,\dots)$ for a constant input.

steady_state_curve(*us_grid*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.steady_state_curve)

Steady-state characteristic over a grid of (scalar) inputs.

steady_state_gain(*us*, *h=1e-05*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/narx.html#FuzzyNARX.steady_state_gain)

Static gain $\partial\mathbf y_s/\partial\mathbf u_s$ by central differences, `(q,m)`.
