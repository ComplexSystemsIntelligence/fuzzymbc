> Mixin with the shared interface and generic fallbacks of the dynamic models. Local linear model at the current operating point.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.DynamicModel.html

# fuzzymbc.dynamic.DynamicModel

classfuzzymbc.dynamic.DynamicModel[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/base.html#DynamicModel)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Mixin with the shared interface and generic fallbacks of the dynamic models.

local_model(*y_hist*, *u_hist*, *u_op*, *H*, *method='taylor'*, *d=None*, *h=0.0001*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/base.html#DynamicModel.local_model)

Local linear model at the current operating point.

Returns `(S,arx)`: the step-response coefficients `S` of shape `(H,q,m)` (response of $\mathbf y(k+j)$ to a unit step of $\mathbf u$ applied at $k$, the input held at `u_op` before) and the local [`ARXModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.ARXModel.html#fuzzymbc.dynamic.ARXModel) or `None`.

The generic implementation differentiates `forecast()` numerically (a Taylor linearization along the free response); the model classes override it with their analytic local models.

n_outputs_=1

number of outputs and inputs (set when fitted)
