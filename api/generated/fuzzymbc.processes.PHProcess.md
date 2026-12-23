> pH neutralization of acetic acid by NaOH in a CSTR (Appendix A.1). States [Na^+], [HAC+AC^-] (mol/l); input F_NaOH (l/min); disturbance F_HAC (l/min); output pH. Time unit: minute, sampling time 0.2 min.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html

# fuzzymbc.processes.PHProcess

classfuzzymbc.processes.PHProcess(*x0=None*, *V=1000.0*, *naoh_in=0.05*, *hac_in=0.32*, *Ka=1.753e-05*, *Kw=1e-14*, *u_min=500.0*, *u_max=530.0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#PHProcess)

Bases: [`Process`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.Process.html#fuzzymbc.processes.Process)

pH neutralization of acetic acid by NaOH in a CSTR (Appendix A.1).

States $[\mathrm{Na}^+]$, $[\mathrm{HAC}+\mathrm{AC}^-]$ (mol/l); input $F_{NaOH}$ (l/min); disturbance $F_{HAC}$ (l/min); output pH. Time unit: minute, sampling time 0.2 min.

$$
V\frac{d[HAC+AC^-]}{dt}=F_{HAC}[HAC]_{in}-(F_{HAC}+F_{NaOH})[HAC+AC^-],\quad
V\frac{d[Na^+]}{dt}=F_{NaOH}[NaOH]_{in}-(F_{HAC}+F_{NaOH})[Na^+].
$$

steady_state_state(*u=None*, *d=None*, *x_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#PHProcess.steady_state_state)

Equilibrium state for constant `u` and `d`.

titration_curve(*F*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#PHProcess.titration_curve)

Steady-state pH as a function of $F_{NaOH}$ (analytic).

## Examples using `fuzzymbc.processes.PHProcess`

!

[Zero-order TS model of a pH process (book Example 3.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_01_ph_zero_order.html)

Zero-order TS model of a pH process (book Example 3.1)

!

[Hybrid fuzzy convolution model of the pH process (book Example 3.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_03_ph_hfcm.html)

Hybrid fuzzy convolution model of the pH process (book Example 3.3)

!

[Antecedents from product-space fuzzy clustering (book Section 4.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_01_clustering_antecedents.html)

Antecedents from product-space fuzzy clustering (book Section 4.4)

!

[MMF model of the pH process with prior knowledge (book Example 4.10)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/05_mmf/plot_02_ph_mmf_prior.html)

MMF model of the pH process with prior knowledge (book Example 4.10)

!

[Gradient-trained TSK models: MBGD-RDA (Wu et al. 2020)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/08_online_learning/plot_02_gradient_tsk.html)

Gradient-trained TSK models: MBGD-RDA (Wu et al. 2020)

!

[Inverse MMF-model based IMC of the pH process (book Example 5.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_01_ph_mmf_imc.html)

Inverse MMF-model based IMC of the pH process (book Example 5.1)

!

[Fuzzy model based predictive control of the pH process (book Example 5.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_02_ph_mpc.html)

Fuzzy model based predictive control of the pH process (book Example 5.4)
