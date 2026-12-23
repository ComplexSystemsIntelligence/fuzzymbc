> Affine MIMO ARX model (a local linear model of a fuzzy model). Static gain (mathbf I-Σmathbf A_i)^-1Σmathbf B_j, shape (q, m). Multi-step prediction from the histories (oldest first) over u_future.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.ARXModel.html

# fuzzymbc.dynamic.ARXModel

classfuzzymbc.dynamic.ARXModel(*A*, *B*, *c*, *nk=1*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel)

Bases: [`DynamicModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.DynamicModel.html#fuzzymbc.dynamic.DynamicModel)

Affine MIMO ARX model (a local linear model of a fuzzy model).

Attributes:

**A**(`na`, `q`, `q`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**B**(`nb`, `q`, `m`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**c**(q,) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**nk**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Dead time (samples).

propertydcgain

Static gain $(\mathbf I-\sum\mathbf A_i)^{-1}\sum\mathbf B_j$, shape `(q,m)`.

forecast(*y_hist*, *u_hist*, *u_future*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.forecast)

Multi-step prediction from the histories (oldest first) over `u_future`.

classmethodfrom_regression(*J*, *d*, *na*, *nb*, *nk*, *n_outputs*, *n_inputs*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.from_regression)

Build from the Jacobian `J` (q × regressors) and offset `d` of a linearized NARX model.

local_model(*y_hist*, *u_hist*, *u_op*, *H*, *method='taylor'*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.local_model)

A linear model is its own local model.

propertyn_inputs_

int([x]) -> integer int(x, base=10) -> integer

Convert a number or string to an integer, or return 0 if no arguments are given. If x is a number, return x.__int__(). For floating-point numbers, this truncates towards zero.

If x is not a number or if base is given, then x must be a string, bytes, or bytearray instance representing an integer literal in the given base. The literal can be preceded by ‘+’ or ‘-’ and be surrounded by whitespace. The base defaults to 10. Valid bases are 0 and 2-36. Base 0 means to interpret the base from the string as an integer literal. >>> int(‘0b100’, base=0) 4

propertyn_outputs_

int([x]) -> integer int(x, base=10) -> integer

Convert a number or string to an integer, or return 0 if no arguments are given. If x is a number, return x.__int__(). For floating-point numbers, this truncates towards zero.

If x is not a number or if base is given, then x must be a string, bytes, or bytearray instance representing an integer literal in the given base. The literal can be preceded by ‘+’ or ‘-’ and be surrounded by whitespace. The base defaults to 10. Valid bases are 0 and 2-36. Base 0 means to interpret the base from the string as an integer literal. >>> int(‘0b100’, base=0) 4

simulate(*u*, *y0=None*, *u0=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.simulate)

Simulate from rest at `y0`/`u0` (constant initial history).

state(*y_past*, *u_past*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.state)

State vector from past outputs `y(k),y(k-1),...` and inputs `u(k-1),u(k-2),...` (newest first).

steady_state(*us*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.steady_state)

Equilibrium output for a constant input `us`.

step_response(*n*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.step_response)

Step-response coefficients $\mathbf S_1,\dots,\mathbf S_n$ (offset removed), `(n,q,m)`.

to_control(*dt=1.0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.to_control)

The linear part as a [`control.StateSpace`](https://python-control.readthedocs.io/en/latest/generated/control.StateSpace.html#control.StateSpace) (the offset `f` is dropped).

to_ss()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/arx.html#ARXModel.to_ss)

State-space matrices `(F,G,H,f)` of the realization described in the module docstring.
