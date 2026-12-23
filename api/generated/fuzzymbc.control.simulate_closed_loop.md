> Simulate a sampled feedback loop. At each sample k: measure y(k) (plus optional noise), compute u(k) = controller.step(r(k...k+H), y(k), d(k)), apply it to the process for one sampling period with disturbance d(k).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html

# fuzzymbc.control.simulate_closed_loop

fuzzymbc.control.simulate_closed_loop(*process*, *controller*, *reference*, *disturbance=None*, *n_steps=None*, *x0=None*, *u0=None*, *noise_std=0.0*, *random_state=None*, *measured_disturbance=True*, *label=''*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/base.html#simulate_closed_loop)

Simulate a sampled feedback loop.

At each sample `k`: measure `y(k)` (plus optional noise), compute `u(k)=controller.step(r(k...k+H),y(k),d(k))`, apply it to the process for one sampling period with disturbance `d(k)`.

Parameters:

**process**`Process`

**controller**[`Controller`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.Controller.html#fuzzymbc.control.Controller)

**reference**(`T`, `q`) `or` (T,) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Reference trajectory; predictive controllers receive the next `controller.preview` samples (the last value is repeated).

**disturbance**(`T`, `r`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), `optional`

Disturbance trajectory (default: the nominal `process.d0`).

**measured_disturbance**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Pass the disturbance to the controller (feedforward) or not.

## Examples using `fuzzymbc.control.simulate_closed_loop`

!

[A fuzzy PI controller in the loop](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_00_fuzzy_pi_control.html)

A fuzzy PI controller in the loop

!

[Inverse MMF-model based IMC of the pH process (book Example 5.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_01_ph_mmf_imc.html)

Inverse MMF-model based IMC of the pH process (book Example 5.1)

!

[Inverse fuzzy model based control of a liquid level process (book Example 5.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_02_liquid_level_inverse.html)

Inverse fuzzy model based control of a liquid level process (book Example 5.2)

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

[Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_02_water_heater_fh_mpc.html)

Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)

!

[Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/13_adaptive_control/plot_01_adaptive_grey_box_mpc.html)

Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)

!

[Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/14_stability_pdc/plot_01_pdc_design.html)

Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)
