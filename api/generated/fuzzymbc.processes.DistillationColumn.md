> Skogestad’s binary distillation column “A” in LV configuration (Appendix A.3). 41 stages (reboiler = stage 1, condenser = stage 41, feed at stage 21), relative volatility 1.5, constant molar flows, linearized liquid dynamics…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DistillationColumn.html

# fuzzymbc.processes.DistillationColumn

classfuzzymbc.processes.DistillationColumn(*x0=None*, *NT=41*, *NF=21*, *alpha=1.5*, *taul=0.063*, *lam=0.0*, *KcB=10.0*, *KcD=10.0*, *dt=2.0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#DistillationColumn)

Bases: [`Process`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.Process.html#fuzzymbc.processes.Process)

Skogestad’s binary distillation column “A” in LV configuration (Appendix A.3).

41 stages (reboiler = stage 1, condenser = stage 41, feed at stage 21), relative volatility 1.5, constant molar flows, linearized liquid dynamics ($\tau_L=0.063$ min), no vapor holdup. The condenser and reboiler levels are stabilized by P controllers ($K_c=10$) on $D$ and $B$. Inputs: reflux $L$ and boilup $V$ (kmol/min); disturbances: feed rate $F$ and composition $z_F$; outputs: top impurity $y_1=1-x_D$ and bottom impurity $y_2=x_B$. Time unit: minute. Port of Skogestad’s MATLAB model `colamod.m`.

steady_state_state(*u=None*, *d=None*, *x_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#DistillationColumn.steady_state_state)

Equilibrium state for constant `u` and `d`.

step(*u*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#DistillationColumn.step)

Apply `u` (zero-order hold) for one sampling period; returns the new output.

## Examples using `fuzzymbc.processes.DistillationColumn`

!

[MIMO TS model of a high-purity distillation column (book Example 4.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/07_mimo/plot_01_distillation_identification.html)

MIMO TS model of a high-purity distillation column (book Example 4.3)

!

[Multivariable fuzzy MPC of a distillation column (book Example 5.5)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/11_multivariable_mpc/plot_01_distillation_mpc.html)

Multivariable fuzzy MPC of a distillation column (book Example 5.5)
