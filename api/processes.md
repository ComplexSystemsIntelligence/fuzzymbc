> Simulated processes (plants) of the case studies. pH reactor, water heater, distillation column, tanks and the Hammerstein test system.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/processes.html

# `fuzzymbc.processes`

Simulated processes (plants) of the case studies.

pH reactor, water heater, distillation column, tanks and the Hammerstein test system.

## Classes

| [`Process`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.Process.html#fuzzymbc.processes.Process)([x0]) | Continuous-time process $\dot{\mathbf x}=f(\mathbf x,\mathbf u,\mathbf d)$, sampled with zero-order hold. |
|---|---|
| [`DiscreteProcess`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DiscreteProcess.html#fuzzymbc.processes.DiscreteProcess)([x0]) | Process given directly in discrete time, $\mathbf x(k+1)=f(\mathbf x(k),\mathbf u(k),\mathbf d(k))$. |
| [`PHProcess`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)([x0, V, naoh_in, hac_in, Ka, Kw, ...]) | pH neutralization of acetic acid by NaOH in a CSTR (Appendix A.1). |
| [`WaterHeater`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)([x0, n_cells, Q_max]) | Electrical water heater with distributed parameters (Appendix A.2). |
| [`DistillationColumn`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DistillationColumn.html#fuzzymbc.processes.DistillationColumn)([x0, NT, NF, alpha, ...]) | Skogestad's binary distillation column "A" in LV configuration (Appendix A.3). |
| [`LiquidLevelTank`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html#fuzzymbc.processes.LiquidLevelTank)([x0, area, c, dt, h_max]) | Liquid level rig of Appendix A.4: $A\,dh/dt=F-c\sqrt h$. |
| [`HammersteinSystem`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)([x0, a1, b1]) | First-order Hammerstein system of Examples 3.2, 4.2 and 5.3. |
| [`TwoTankSystem`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html#fuzzymbc.processes.TwoTankSystem)([x0, A1, A2, c1, c2, dt]) | Two tanks in series with square-root outflows (input: inflow; output: lower level). |

## Functions

| [`ph_from_state`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.ph_from_state.html#fuzzymbc.processes.ph_from_state)(na, ac[, Ka, Kw]) | pH from the sodium and total acetate concentrations (book eq. |
|---|---|
