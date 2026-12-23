# 13 Control with block-oriented fuzzy models

> The structure of block-oriented models simplifies their use in control: when the nonlinearity is static and invertible, it can be cancelled, and what remains is linear.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/13-control-with-block-oriented-fuzzy.html

## Chapter 13
Control with block-oriented fuzzy models

The structure of block-oriented models simplifies their use in control: when the nonlinearity is static and invertible, it can be cancelled, and what remains is linear. This chapter first explains the idea of cancellation and its conditions. It then derives three controllers: the predictor–corrector controller, an explicit control law from the hybrid fuzzy convolution model that needs no optimization; a generalized predictive controller with the same model, whose step response is scheduled by the measured flow; and the fuzzy Hammerstein model based predictive controller, which turns nonlinear MPC into a linear one by inverting the static part, provided the input constraints are mapped correctly. All three control the simulated water heater of Chapter [7](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1610007).

### 13.1 Cancelling a static nonlinearity

If the nonlinearity of a model is static and invertible, the controller can cancel it: it computes what the static block should deliver and inverts the static map to obtain the input. For the fuzzy Hammerstein model the static map acts on the input, v=f(u), and the linear dynamics follow; a controller that computes the desired intermediate signal v and applies u=f−1(v) sees a linear process, because f(f−1(v))=v (fig. [13.1]). Linear predictive control then applies, with a quadratic program and no linearization. For the HFCM the static map acts on the filtered input, so the inverse appears in the predictor instead.

Three conditions make the cancellation work. The static map must be monotone, so that its inverse exists and is unique; the identification with monotonicity constraints of Chapter [7](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1610007) guarantees this. It must be accurate, because an error of the static map becomes a gain error of the linear loop, which the feedback has to correct. And the process must really be block-oriented: if its dynamics change with the operating point, as those of the heater do with the flow, the linear part must be scheduled, as the HFCM does. Compared with the general fuzzy MPC of Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011), nothing has to be linearized: the cancellation is exact wherever the static map is invertible.

![Figure 13.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web70x.svg)

Figure 13.1. Cancelling the static nonlinearity of a (fuzzy) Hammerstein model. The predictive controller works on the intermediate variablev, for which the model is linear; the inverse of the static map convertsvinto the input u.

### 13.2 Control with the hybrid fuzzy convolution model

The control law. The predictor–corrector controller (PCC) [[54](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:1999:pcc)] is a predictive controller reduced to its simplest form: one future move (Hc=1), one predicted sample (Hp1=Hp). The input is held constant from now on and chosen so that the predicted output reaches the reference trajectory Hp samples ahead. The prediction is the hybrid HFCM prediction ([3.22](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-99003r22)), extended to Hp steps: starting from the measured output y(k) and the steady input us=fs−1(y(k)) that would keep it, the output changes by the local gain Ks(us) times the difference between the filtered future input and us,

| ŷ(k+Hp)=y(k)+Ks(us)(u(k)∑i=1Hphi+∑i=Hp+1Nhiu(k−i+Hp)−us). | (13.1) |
|---|---|

The first sum is the part of the impulse response that the new, held input affects within the horizon, the second the contribution of the past inputs. Setting ŷ(k+Hp)=w(k+Hp) and solving for u(k) gives the explicit law

| u(k)=(w(k+Hp)−y(k))∕Ks(us)+us−∑i=Hp+1Nhiu(k−i+Hp)∑i=1Hphi. | (13.2) |
|---|---|

Prediction and correction. The name describes the two halves of every sample: the HFCM predicts the effect of the input, and the measured output corrects the prediction, because every prediction restarts from y(k) and from us=fs−1(y(k)). No optimization is needed, and no offset remains: in steady state the law requires w=y. The prediction horizon Hp is the only tuning parameter: a short horizon gives a fast, aggressive controller, a long one a cautious controller that waits for the slow part of the response. The measured flow rate enters through hi(F) and fs(⋅,F), so the controller adapts to it at once (fig. [13.2]).

![Figure 13.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web71x.svg)

Figure 13.2. Control with the hybrid fuzzy convolution model. The measured temperature and flow give the steady inputusthat would keep the present temperature, the local gain and the impulse response; the PCC law (or the GPC) computes the input that brings the prediction to the reference trajectory.

GPC with the HFCM. The PCC plans one move and looks at one future sample. The GPC of Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011) with the HFCM as prediction model plans several moves, penalizes them and respects rate limits. The step response at the current operating point is Sj=Ks(us)∑ ⁡l≤jhl, the local gain of the static map times the cumulative normalized impulse response, and the free response is the hybrid HFCM prediction with the input held (FuzzyMPC with an HFCM model). The flow rate schedules both the impulse response and the static map, so the controller adapts to it at once [[55](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:hfcmpc)]. The loop is that of fig. [13.2], with the QP in place of the explicit law.

### 13.3 Fuzzy Hammerstein model based predictive control

Control on the intermediate variable. With the FH model the GPC runs on the intermediate variable v=f(u) (fig. [13.1]): the model from v to y is the linear part of the FH model, so the prediction is linear, its dynamic matrix is constant, and the optimization is a QP. The input is then u=f−1(v), exact for a monotone static map [[21](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:fh)].

Mapping the constraints. The constraints are given on u but the QP works on v. Input bounds map directly, f(umin ⁡)≤v≤f(umax ⁡), because f is monotone. Rate constraints on u do not map to fixed bounds on Δv, because the gain of f changes along the horizon: a move of 0.1 in u is a large move of v where f is steep and a small one where it is flat. They are refined iteratively: the bounds on v(k+l) are recomputed from the images of u(k+l−1)±Δumax ⁡ of the previous solution until the input trajectory satisfies the constraints (algorithm [13.1]). For the same reason the move suppression can be scaled by the squared local gain, λ=λ0K(u)2, so that it acts on input moves rather than on moves of v.

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web72x.svg)

In fuzzymbc.PredictorCorrector(hfcm, hp) implements ([13.2]); FuzzyMPC accepts an HFCM as prediction model; FuzzyHammersteinMPC(fh, ...) implements algorithm [13.1]. 

Example 13.1: PCC and GPC with the HFCM on the water heater (first edition, Examples 5.6–5.7)

The outlet temperature of the heater (fig. [7.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-163001r1)) follows a sequence of set points while the flow rate drops from 70 to 55 l/h. The HFCM of example [7.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-172001r1) is used in both controllers:

```
limits = dict(u_min=0.0, u_max=1.0)
pcc = PredictorCorrector(hfcm, hp=8, **limits)
gpc = FuzzyMPC(
    hfcm, hp1=1, hp2=15, hc=2, lam=50.0, imc=False, du_max=0.2, **limits
)
runs = 
for ctrl, label in [(pcc, "PCC-HFCM"), (gpc, "GPC-HFCM")]:
    # _Flow passes the measured flow rate to the controller
    runs.append(
        simulate_closed_loop(
            WaterHeater(),
            _Flow(ctrl),
            r,
            disturbance=D,
            x0=x0,
            u0=[0.4],
            label=label,
        )
    )

```

The PCC (integral squared error 448.4, sample sum multiplied by Ts) and the GPC-HFCM (386.9) both clearly outperform a PI controller whose parameters were optimized for this experiment (1046, fig. [13.3]). Between the two model-based controllers there is a trade-off rather than a winner: the GPC-HFCM has the smaller error, the PCC the smoother input (total variation of the input 3.244 against 4.150; PI 4.818). The first edition ran the PCC on the laboratory heater in real time; here the heater is simulated.

!

Figure 13.3. The predictor–corrector controller and the GPC with the HFCM follow the set points of the water heater, also after the flow rate drops at 600 s; an optimized PI controller is slower.



Example 13.2: Fuzzy Hammerstein MPC of the water heater (first edition, Example 5.8)

The FH model of example [7.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-172026r2) controls the heater in the GPC with input bounds and a rate limit |Δu|≤0.1; a GPC with a linear ARX model of the same data, tuned for a smooth response, is the benchmark:

```
common = dict(
    hp1=3,
    hp2=15,
    hc=2,
    u_min=0.0,
    u_max=1.0,
    du_max=0.1,
    imc=True,
    disturbance="equation",
    filter_coef=0.8,
)
fhmpc = FuzzyHammersteinMPC(fh, lam=0.05, **common)
gpc = LinearMPC(arx, lam=50.0, **common)
runs = [
    simulate_closed_loop(WaterHeater(), ctrl, r, x0=x0, u0=[0.2], label=label)
    for ctrl, label in [(fhmpc, "FH-MPC"), (gpc, "linear GPC")]
]

```

The FH-MPC reaches an integral squared error of 804.8, the linear GPC 1030 (fig. [13.4]). Both controllers predict with one-step-ahead models; the filtered model error is therefore handled as a constant equation error and propagated through the linear dynamics (disturbance="equation", the CARIMA assumption of example [11.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-219001r1)), since a constant output offset would leave a steady-state error; the error is low-pass filtered because the propagation amplifies its sample-to-sample fluctuations. In most samples the unconstrained solution is feasible; the constraint refinement is needed during large set-point changes. If the refined QP has no feasible solution, fuzzymbc keeps the intermediate variable at its previous value and clips the input to its bounds; such samples are recorded in info["infeasible"].

!

Figure 13.4. The FH-MPC cancels the static nonlinearity of the heating power and respects the rate limit; the linear GPC with one gain responds less evenly across the operating range.

The PCC with the Wiener-type fuzzy convolution model is described in [[54](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:1999:pcc)], GPC with the HFCM in [[55](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:hfcmpc)], and FH-model based MPC with constraint handling in [[21](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:fh)].

In a nutshell: Control with block-oriented models

- A monotone, accurate static map can be cancelled by its inverse; the controller then sees linear dynamics.
- PCC: explicit Hp-step inverse of the hybrid HFCM prediction; prediction from the model, correction from the measurement; no optimization.
- GPC-HFCM: step response scheduled by the measured flow through the impulse response and the static gain.
- FH-MPC: linear GPC on the intermediate variable, exact inversion, iterative mapping of rate constraints.

### Questions

1.
Why does the PCC need no optimization? Which tuning parameter remains?

2.
Why do rate constraints on u not map to fixed bounds on Δv?

3.
When would the cancellation of the static nonlinearity fail?
