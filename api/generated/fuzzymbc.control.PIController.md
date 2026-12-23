> Discrete PI controller in velocity form (book eq. 5.31). u(k)=u(k-1)+q_0e(k)+q_1e(k-1) with q_0=K(1+Δ t/T_i), q_1=-K, with anti-windup by input clipping.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html

# fuzzymbc.control.PIController

classfuzzymbc.control.PIController(*K*, *Ti*, *dt*, *u_min=-inf*, *u_max=inf*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/base.html#PIController)

Bases: [`Controller`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.Controller.html#fuzzymbc.control.Controller)

Discrete PI controller in velocity form (book eq. 5.31).

$u(k)=u(k-1)+q_0e(k)+q_1e(k-1)$ with $q_0=K(1+\Delta t/T_i)$, $q_1=-K$, with anti-windup by input clipping.

## Examples using `fuzzymbc.control.PIController`

!

[A fuzzy PI controller in the loop](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_00_fuzzy_pi_control.html)

A fuzzy PI controller in the loop

!

[Inverse fuzzy model based control of a liquid level process (book Example 5.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_02_liquid_level_inverse.html)

Inverse fuzzy model based control of a liquid level process (book Example 5.2)

!

[Fuzzy model based predictive control of the pH process (book Example 5.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_02_ph_mpc.html)

Fuzzy model based predictive control of the pH process (book Example 5.4)

!

[Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_01_water_heater_pcc_gpc.html)

Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)
