> Two tanks in series with square-root outflows (input: inflow; output: lower level). A_1dot h_1=F-c_1sqrth_1, A_2dot h_2=c_1sqrth_1-c_2sqrth_2.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html

# fuzzymbc.processes.TwoTankSystem

classfuzzymbc.processes.TwoTankSystem(*x0=None*, *A1=30.0*, *A2=30.0*, *c1=2.0*, *c2=2.0*, *dt=2.5*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#TwoTankSystem)

Bases: [`Process`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.Process.html#fuzzymbc.processes.Process)

Two tanks in series with square-root outflows (input: inflow; output: lower level).

$A_1\dot h_1=F-c_1\sqrt{h_1}$, $A_2\dot h_2=c_1\sqrt{h_1}-c_2\sqrt{h_2}$. A second-order nonlinear plant with an unmeasured state, used as the simulated counterpart of the book’s laboratory rig (Examples 4.6, 5.9). Levels in percent of the tank height; sampling time 2.5 s.

steady_state_state(*u=None*, *d=None*, *x_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#TwoTankSystem.steady_state_state)

Equilibrium state for constant `u` and `d`.

## Examples using `fuzzymbc.processes.TwoTankSystem`

!

[Least-squares estimation of a linear ARX model (book Example 4.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_01_arx_least_squares.html)

Least-squares estimation of a linear ARX model (book Example 4.1)

!

[Model order selection by false nearest neighbors (Feil, Abonyi & Szeifert 2004)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_02_model_order.html)

Model order selection by false nearest neighbors (Feil, Abonyi & Szeifert 2004)

!

[Evolving TS model on a drifting process (Angelov & Filev 2004)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/08_online_learning/plot_01_evolving_ts.html)

Evolving TS model on a drifting process (Angelov & Filev 2004)

!

[Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/13_adaptive_control/plot_01_adaptive_grey_box_mpc.html)

Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)

!

[Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/14_stability_pdc/plot_01_pdc_design.html)

Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)
