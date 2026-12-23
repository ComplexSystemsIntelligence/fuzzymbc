> HFCM-based predictor–corrector controller (PCC, book Section 5.6). The control rule requires hat y(k+H_p)=w(k+H_p) with the input held constant, using the series-parallel HFCM prediction with the reference point u_s=f_s^-1(y(k)):

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PredictorCorrector.html

# fuzzymbc.control.PredictorCorrector

classfuzzymbc.control.PredictorCorrector(*hfcm*, *hp=5*, *u_min=-inf*, *u_max=inf*, *d_index=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/inverse.html#PredictorCorrector)

Bases: [`Controller`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.Controller.html#fuzzymbc.control.Controller)

HFCM-based predictor–corrector controller (PCC, book Section 5.6).

The control rule requires $\hat y(k+H_p)=w(k+H_p)$ with the input held constant, using the series-parallel HFCM prediction with the reference point $u_s=f_s^{-1}(y(k))$:

$$
u(k)=\frac{\big(w(k+H_p)-y(k)\big)/K_s(u_s)+u_s-\sum_{i=H_p+1}^{N}h_iu(k-i+H_p)}
{\sum_{i=1}^{H_p}h_i}.
$$

The correction step is implicit: every prediction restarts from the measured output.

## Examples using `fuzzymbc.control.PredictorCorrector`

!

[Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_01_water_heater_pcc_gpc.html)

Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)
