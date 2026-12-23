> Hybrid fuzzy convolution model. Static (steady-state) model with predict taking rows [v, d_1,..., d_r] (a TSModel; a zero-order model on a Ruspini grid is the linear interpolation of a tabulated steady-state characteristic).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.HFCM.html

# fuzzymbc.dynamic.HFCM

classfuzzymbc.dynamic.HFCM(*static*, *irm*, *n_irm=100*, *dt=1.0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM)

Bases: [`DynamicModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.DynamicModel.html#fuzzymbc.dynamic.DynamicModel)

Hybrid fuzzy convolution model.

Parameters:

**static**`fitted``model`

Static (steady-state) model with `predict` taking rows `[v,d_1,...,d_r]` (a [`TSModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.TSModel.html#fuzzymbc.ts.TSModel); a zero-order model on a Ruspini grid is the linear interpolation of a tabulated steady-state characteristic).

**irm**`ImpulseResponse`

**n_irm**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Length $N$ of the convolution.

**dt**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Sampling time.

Examples

```
>>> import numpy as np
>>> from fuzzymbc import TSModel
>>> us = np.linspace(0, 1, 11)
>>> static = TSModel(n_sets=11, order=0).fit(us[:, None], us ** 2)
>>> m = HFCM(static, FirstOrderIRM(tau=5.0), n_irm=60, dt=1.0)
>>> y = m.simulate(np.ones(100), u0=0.0)
>>> round(float(y[-1]), 3)
1.0

```

filtered_input(*u*, *d=None*, *u0=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.filtered_input)

$v(k)=\sum_{j=1}^N h_j u(k-j)$ for every sample (`d` may be a sequence).

forecast(*y_hist*, *u_hist*, *u_future*, *d=None*, *mode='hybrid'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.forecast)

Prediction of $y(k+1),\dots,y(k+H)$ from the measured $y(k)$ (`y_hist[-1]`).

`mode="hybrid"`: series-parallel form, $\hat y(k+j)=y(k)+K_s(u_s)
\,(v(k+j)-u_s)$ with $u_s=f_s^{-1}(y(k))$ (book eq. 5.48); `mode="wiener"`: $\hat y(k+j)=f_s(v(k+j))+[y(k)-f_s(v(k))]$ (parallel model with a constant output correction). `u_hist` holds the past inputs in time order (`u_hist[-1]` = $u(k-1)$); it is padded with its first value when shorter than the IRM.

inverse_static(*y*, *d=None*, *prefer=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.inverse_static)

Steady-state input producing output `y` ($f_s^{-1}$).

local_model(*y_hist*, *u_hist*, *u_op*, *H*, *method='taylor'*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.local_model)

Local step response at the steady state that belongs to the current output.

The operating point of a convolution model is its steady state: the input $u_s=f_s^{-1}(y(k))$ that would keep the current output; the local model is the impulse response scaled by the static gain there.

predict_hybrid(*u*, *y*, *d=None*, *u0=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.predict_hybrid)

Series-parallel (hybrid) one-step prediction of the book (eq. 3.66).

$\hat y(k+1)=y(k)+K_s\big(\sum_j h_ju(k+1-j)-u_s(k)\big)$ with $u_s(k)=f_s^{-1}(y(k))$ and the local gain $K_s$ at $u_s(k)$.

simulate(*u*, *d=None*, *u0=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.simulate)

Wiener-type free-run prediction $\hat y(k)=f_s(v(k),\mathbf d(k))$.

steady_state(*us*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.steady_state)

Steady-state output $f_s(u_s,\mathbf d)$.

steady_state_gain(*us*, *d=None*, *method='taylor'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.steady_state_gain)

Static gain $K_s=\partial f_s/\partial u_s$.

step_response(*us*, *d=None*, *n=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#HFCM.step_response)

Local step-response coefficients $S_j=K_s\sum_{l\le j}h_l$ at the operating point.
