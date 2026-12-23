> Constraints on the local ARX models of a SISO dynamic TS model. Number of rules and orders of the local models. Stability of every local model (see stability_conditions(); True means "book").

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.arx_constraints.html

# fuzzymbc.identify.arx_constraints

fuzzymbc.identify.arx_constraints(*n_rules*, *na*, *nb*, ***, *stable=False*, *hammerstein=False*, *gain=None*, *settling=None*, *steady_state=None*, *sign_pattern=False*, *nonnegative_b=False*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/constraints.html#arx_constraints)

Constraints on the local ARX models of a SISO dynamic TS model.

Parameters:

**n_rules, na, nb**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Number of rules and orders of the local models.

**stable**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)`or` {“book”, “exact”}

Stability of every local model (see [`stability_conditions()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.stability_conditions.html#fuzzymbc.identify.stability_conditions); `True` means `"book"`).

**hammerstein**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Equal autoregressive coefficients in all rules (the dynamics do not depend on the operating point, a Hammerstein system).

**gain**(`gmin`, `gmax`), `optional`

Per-rule bounds on the static gain (arrays of length `n_rules` or scalars).

**settling**(`tmin`, `tmax`, `Ts`), `optional`

Per-rule bounds on the (99%) settling time, `na<=2`.

**steady_state**(`us`, `ysmin`, `ysmax`), `optional`

Bounds on the steady-state output of rule `i` at input `us[i]`.

**sign_pattern**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

$a_1\ge0,\ a_2\le0,\dots$ (well sampled, overdamped process).

**nonnegative_b**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

$b^i_1\ge0$ (the input increases the output).

Examples

```
>>> C = arx_constraints(2, 2, 1, stable=True)
>>> theta = np.array([1.2, -0.5, 0.1, 0.0, 0.5, -0.1, 0.3, 1.0])   # both stable, real poles
>>> C.violation(theta) == 0.0
True

```
