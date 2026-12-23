> Predictive controller for fuzzy (and other nonlinear) dynamic models. Minimum and maximum prediction horizon and control horizon. Output weights. lam: move suppression weights (per input).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html

# fuzzymbc.control.FuzzyMPC

classfuzzymbc.control.FuzzyMPC(*model*, *hp1=1*, *hp2=10*, *hc=2*, *Q=1.0*, *lam=0.1*, *linearization='lpv'*, *free_response='nonlinear'*, *strategy='linearized'*, *imc=True*, *filter_coef=0.0*, *u_min=None*, *u_max=None*, *du_max=None*, *y_min=None*, *y_max=None*, *max_iter=20*, *tol=1e-06*, *fd_step=0.0001*, *disturbance='output'*, *record=False*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/mpc.html#FuzzyMPC)

Bases: `_MPCBase`

Predictive controller for fuzzy (and other nonlinear) dynamic models.

Parameters:

**model**`FuzzyNARX`, `HFCM`, `FuzzyHammerstein` or [`any`](https://docs.python.org/3/builtins/functions.html#any)`model``with``forecast`

**hp1, hp2, hc**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Minimum and maximum prediction horizon and control horizon.

**Q**[`float`](https://docs.python.org/3/builtins/functions.html#float)`or` (q,) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Output weights. `lam`: move suppression weights (per input).

**linearization**{“lpv”, “taylor”}

**free_response**{“nonlinear”, “linear”}

**strategy**{“linearized”, “nmpc”}

`"linearized"`: one linearization per sample (instantaneous linearization, book Section 5.4); `"nmpc"`: Gauss–Newton SQP on the nonlinear multi-step prediction (successive linearization along the predicted trajectory).

**imc**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Model-error compensation with the filtered one-step prediction error (the IMC scheme of the book).

**disturbance**{“output”, “equation”}

How the model error enters the prediction. `"output"` (default, the book and DMC): a constant offset of the predicted outputs. `"equation"`: a constant equation error whose response through the local autoregressive dynamics is added (`disturbance_response()`), which removes the steady-state offset left by a one-step-ahead error for slow, well-damped processes; near-integrating processes amplify it.

**filter_coef**[`float`](https://docs.python.org/3/builtins/functions.html#float)`in` [0, 1)

Coefficient of the first-order error filter $K_f$.

**u_min, u_max, du_max, y_min, y_max**[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like), `optional`

Constraints.

**max_iter, tol**[`int`](https://docs.python.org/3/builtins/functions.html#int), [`float`](https://docs.python.org/3/builtins/functions.html#float)

Iterations of the NMPC solver.

**record**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values), default=False

Keep, for every sample, the reference trajectory, the free response, the optimal predicted output and the planned inputs over the horizon in `info["predictions"]` (for analysis and plots).

## Examples using `fuzzymbc.control.FuzzyMPC`

!

[The receding-horizon principle and the tuning parameters of MPC](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_00_receding_horizon.html)

The receding-horizon principle and the tuning parameters of MPC

!

[Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_01_sixteen_configurations.html)

Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3)

!

[Fuzzy model based predictive control of the pH process (book Example 5.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_02_ph_mpc.html)

Fuzzy model based predictive control of the pH process (book Example 5.4)

!

[Multivariable fuzzy MPC of a distillation column (book Example 5.5)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/11_multivariable_mpc/plot_01_distillation_mpc.html)

Multivariable fuzzy MPC of a distillation column (book Example 5.5)

!

[Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_01_water_heater_pcc_gpc.html)

Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)

!

[Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/13_adaptive_control/plot_01_adaptive_grey_box_mpc.html)

Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)

!

[Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/14_stability_pdc/plot_01_pdc_design.html)

Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)
