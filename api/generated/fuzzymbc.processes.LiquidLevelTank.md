> Liquid level rig of Appendix A.4: A,dh/dt=F-csqrt h. A=10 cm^2, c=1, level h∈[0,100] cm (the tank overflows at h_max = 100 cm), inflow F∈[0,15]; sampling time 10 s.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html

# fuzzymbc.processes.LiquidLevelTank

classfuzzymbc.processes.LiquidLevelTank(*x0=None*, *area=10.0*, *c=1.0*, *dt=10.0*, *h_max=100.0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#LiquidLevelTank)

Bases: [`Process`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.Process.html#fuzzymbc.processes.Process)

Liquid level rig of Appendix A.4: $A\,dh/dt=F-c\sqrt h$.

$A=10\ \mathrm{cm}^2$, $c=1$, level $h\in[0,100]$ cm (the tank overflows at `h_max` = 100 cm), inflow $F\in[0,15]$; sampling time 10 s.

steady_state_state(*u=None*, *d=None*, *x_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#LiquidLevelTank.steady_state_state)

Equilibrium state for constant `u` and `d`.

step(*u*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#LiquidLevelTank.step)

Apply `u` (zero-order hold) for one sampling period; returns the new output.

## Examples using `fuzzymbc.processes.LiquidLevelTank`

!

[Operating points, local linear models, poles and gains](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_05_operating_point.html)

Operating points, local linear models, poles and gains

!

[A fuzzy PI controller in the loop](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_00_fuzzy_pi_control.html)

A fuzzy PI controller in the loop

!

[Inverse fuzzy model based control of a liquid level process (book Example 5.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_02_liquid_level_inverse.html)

Inverse fuzzy model based control of a liquid level process (book Example 5.2)
