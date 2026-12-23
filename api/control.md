> Fuzzy model-based controllers: inverse/IMC, predictor-corrector, GPC/MPC, NMPC, adaptive. Inverse-model control, PCC, fuzzy and linear MPC, DMC, nonlinear MPC, FH-MPC, adaptive MPC, PDC, PI; closed-loop simulation.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/control.html

# `fuzzymbc.control`

Fuzzy model-based controllers: inverse/IMC, predictor-corrector, GPC/MPC, NMPC, adaptive.

Inverse-model control, PCC, fuzzy and linear MPC, DMC, nonlinear MPC, FH-MPC, adaptive MPC, PDC, PI; closed-loop simulation.

## Classes

| [`Controller`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.Controller.html#fuzzymbc.control.Controller)() | Base class of discrete-time controllers. |
|---|---|
| [`ClosedLoopResult`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.ClosedLoopResult.html#fuzzymbc.control.ClosedLoopResult)(t, y, u, r[, d, info, label]) | Closed-loop simulation result with standard performance indices. |
| [`History`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.History.html#fuzzymbc.control.History)(n, y0, u0) | Rolling buffers of past outputs and inputs (time order, newest last). |
| [`PIController`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController)(K, Ti, dt[, u_min, u_max]) | Discrete PI controller in velocity form (book eq. |
| [`FuzzyPIController`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyPIController.html#fuzzymbc.control.FuzzyPIController)(fuzzy_system, Ke, Kde, Kdu) | Fuzzy PI-type controller in velocity form (book Chapter 10). |
| [`FuzzyMPC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(model[, hp1, hp2, hc, Q, lam, ...]) | Predictive controller for fuzzy (and other nonlinear) dynamic models. |
| [`LinearMPC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.LinearMPC.html#fuzzymbc.control.LinearMPC)(arx[, n_outputs, n_inputs]) | GPC/MPC with a fixed linear (affine) ARX model — the linear benchmark of the case studies. |
| [`DMC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.DMC.html#fuzzymbc.control.DMC)(step_response[, n_model]) | Dynamic matrix control with a fixed step-response model (SISO or MIMO). |
| [`InverseModelController`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.InverseModelController.html#fuzzymbc.control.InverseModelController)(model[, ...]) | Inverse fuzzy model based control in an IMC structure. |
| [`PredictorCorrector`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PredictorCorrector.html#fuzzymbc.control.PredictorCorrector)(hfcm[, hp, u_min, u_max, ...]) | HFCM-based predictor–corrector controller (PCC, book Section 5.6). |
| [`FuzzyHammersteinMPC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyHammersteinMPC.html#fuzzymbc.control.FuzzyHammersteinMPC)(fh[, hp1, hp2, hc, lam, ...]) | GPC with a fuzzy Hammerstein model (book Section 5.8). |
| [`AdaptiveFuzzyMPC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.AdaptiveFuzzyMPC.html#fuzzymbc.control.AdaptiveFuzzyMPC)(model[, forgetting, P0, ...]) | Fuzzy MPC with recursive, constrained adaptation of the rule consequents (book Section 5.9). |
| [`PDCController`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PDCController.html#fuzzymbc.control.PDCController)(narx, gains[, u_min, u_max]) | PDC state feedback around the model equilibrium at the (SISO) set point. |

## Functions

| [`simulate_closed_loop`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(process, controller, ...) | Simulate a sampled feedback loop. |
|---|---|
| [`rule_state_space`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.rule_state_space.html#fuzzymbc.control.rule_state_space)(narx) | State-space matrices `(F_i,G_i,H,f_i)` of the local models of every rule of a SISO/MIMO fuzzy NARX model. |
| [`dynamic_matrix`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.dynamic_matrix.html#fuzzymbc.control.dynamic_matrix)(S, hp1, hp2, hc) | Block dynamic matrix $\boldsymbol\Theta$ from step-response coefficients. |
| [`solve_gpc_qp`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.solve_gpc_qp.html#fuzzymbc.control.solve_gpc_qp)(Theta, p, w, Qdiag, Ldiag, ...) | Solve one GPC step. |
