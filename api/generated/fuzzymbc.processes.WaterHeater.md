> Electrical water heater with distributed parameters (Appendix A.2). Three heat balances (cartridge h, water w, pipe wall p) are discretized into n_cells compartments of equal volume:

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html

# fuzzymbc.processes.WaterHeater

classfuzzymbc.processes.WaterHeater(*x0=None*, *n_cells=8*, *Q_max=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#WaterHeater)

Bases: [`Process`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.Process.html#fuzzymbc.processes.Process)

Electrical water heater with distributed parameters (Appendix A.2).

Three heat balances (cartridge $h$, water $w$, pipe wall $p$) are discretized into `n_cells` compartments of equal volume:

$$
\begin{split}V_h\rho_hC_{ph}\dot T_h&=Q(u)-\alpha_1A_1(T_h-T_w),\\
V_w\rho_wC_{pw}\dot T_w+(F\rho C_p)_w\,\partial_zT_w&=\alpha_1A_1(T_h-T_w)-\alpha_2A_2(T_w-T_p),\\
V_p\rho_pC_{pp}\dot T_p&=\alpha_2A_2(T_w-T_p)-\alpha_eA_e(T_p-T_e),\end{split}
$$

with the heating power $Q(u)=Q_M[u-\sin(2\pi u)/(2\pi)]$, a static nonlinearity of the control signal $u\in[0,1]$. Disturbances: flow rate $F$ (l/h), inlet temperature $T_{in}$ and ambient temperature $T_e$ (°C). Output: outlet water temperature. Time unit: second; sampling time 2 s.

The maximal power $Q_M$ is not printed in the book; with $Q_M=2017$ W the steady states of this simulator coincide (to machine precision) with the 35 steady states that the original Simulink model of the 2003 book produced (`stacgen.m`, stored in [`fuzzymbc.datasets.load_water_heater_steady_states()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_steady_states.html#fuzzymbc.datasets.load_water_heater_steady_states)), which confirms that the eight-cell discretization is the one of the book. The laboratory rig itself is not available: all water-heater results of this package are simulation results.

steady_state_state(*u=None*, *d=None*, *x_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#WaterHeater.steady_state_state)

Equilibrium state for constant `u` and `d`.

step(*u*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#WaterHeater.step)

Exact zero-order-hold discretization (the model is linear in the state).

## Examples using `fuzzymbc.processes.WaterHeater`

!

[HFCM of an electrical water heater (book Example 4.11)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/06_block_oriented/plot_01_water_heater_hfcm.html)

HFCM of an electrical water heater (book Example 4.11)

!

[Fuzzy Hammerstein model of the water heater (book Examples 4.12–4.13)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/06_block_oriented/plot_02_water_heater_fh.html)

Fuzzy Hammerstein model of the water heater (book Examples 4.12–4.13)

!

[Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_01_water_heater_pcc_gpc.html)

Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)

!

[Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_02_water_heater_fh_mpc.html)

Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)
