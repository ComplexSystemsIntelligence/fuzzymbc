# 14 Adaptive grey-box predictive control

> When the process changes, the model must follow. This chapter combines the recursive least squares of Chapter 4 with the fuzzy predictive controller of Chapter 11.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/14-adaptive-grey-box-predictive-control.html

## Chapter 14
Adaptive grey-box predictive control

When the process changes, the model must follow. This chapter combines the recursive least squares of Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) with the fuzzy predictive controller of Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011). It first explains why adaptation in closed loop is delicate: the data a controller produces are poorly exciting, and an adapted model can drift into physically meaningless regions while still predicting the next sample well. The remedy is to keep the prior knowledge of Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) during adaptation, by projecting every recursive estimate onto the constraints. The example compares three controllers on a two-tank process whose outflow valve is partly closed during operation: with a fixed model, with unconstrained adaptation and with grey-box adaptation.

### 14.1 Why adaptation needs prior knowledge

Adaptation in closed loop. Processes change while they run: a valve is throttled, a heat exchanger fouls, a catalyst ages. A model identified once becomes wrong, and a model-based controller built on it performs worse or fails. Recursive least squares with forgetting (Section [4.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1200004.5)) adapts the consequents of a TS model from the data of the closed loop at every sample, so the model can follow the change; the controller then always works with the current model. This is indirect adaptive control: identify, then control with the identified model, at every sample.

Why closed-loop data are poor. Closed-loop data, however, are poorly exciting. A good controller keeps the process near the set point, the input moves little and in a pattern dictated by the controller, and the output varies mostly with the noise. In the language of Section [4.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1090004.2), the matrix ΦTΦ is nearly singular, and the directions of the parameter space that the data do not determine are free to drift. With forgetting, old information is discarded continuously, so the covariance P grows in these directions (estimator windup), and a single disturbance can then move the estimate far. The adapted parameters may describe unstable local models or gains of the wrong sign, although the one-step prediction stays good, because the data do not test these properties. A predictive controller that uses such a model computes wrong moves.

Grey-box adaptation. Prior knowledge is exactly the information the closed-loop data lack. Projecting the recursive estimate onto the constraints of Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004), stability, gain bounds, sign patterns, in the metric of the RLS covariance ([4.13](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-123001r13)), keeps the model physically sound: the projection moves the poorly determined directions, which the constraints fix, and keeps the well determined ones, which the data fix. The adaptation is grey-box: the data adapt what they can determine, and knowledge holds the rest (fig. [14.1]).

![Figure 14.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web73x.svg)

Figure 14.1. Adaptive grey-box predictive control. The consequent parameters are updated from closed-loop data and projected onto the set allowed by prior knowledge before the controller uses them.

### 14.2 Recursive grey-box adaptation

After every sample the regression row of the new data point is formed with the current firing strengths: for the global objective it is the row

| [β1(k)φe(k)T⋯βc(k)φe(k)T] |
|---|

of ([4.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-116001r6)), for the local objective one weighted row per rule (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)). the parameters are updated by RLS with forgetting ([4.10](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-120001r10)), and, if the estimate violates the prior knowledge, it is replaced by its projection ([4.13](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-123001r13)) in the metric of the RLS covariance. The projected model is used by the fuzzy MPC of Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011) at the next sample (fig. [14.1]). An invalid estimate is never published: if the constraints are contradictory, or the solver cannot certify the projection, the controller keeps the last valid model and records the sample in info["projection_failed"]. The forgetting factor sets the memory of the estimator: with λf=0.99 the last about 1∕(1−λf)=100 samples dominate the estimate. A short memory follows fast changes but amplifies the windup of poorly excited directions; with the projection, a shorter memory can be afforded, because the constraints bound what the windup can do.

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web74x.svg)

In fuzzymbc.AdaptiveFuzzyMPC(model, forgetting, P0, constraints, estimation, ...) implements algorithm [14.1]; without constraints it adapts without projection. 

Example 14.1: A two-tank process with a changing outflow (first edition, Example 5.9)

A TS model of the two-tank process (fig. [14.2]; five rules on the level, second-order local models) is identified with stability, gain and sign constraints; after 3000 s the outflow valve of the lower tank is partly closed, which raises the gain and slows the process:

![Diagram](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web75x.svg)

Figure 14.2. The two-tank process: the pump inflow is the input, the level of the lower tank the output.

```
prior = arx_constraints(
    5, na=2, nb=1, stable=True, gain=(0.0, 20.0), sign_pattern=True
)
ts = TSModel(
    antecedent=ant,
    antecedent_features=[0],
    estimation="global",
    constraints=prior,
)
model = FuzzyNARX(ts, na=2, nb=1).fit(u_id, y_id)
settings = dict(
    hp1=1, hp2=12, hc=2, lam=0.5, u_min=0.0, u_max=20.0, imc=False
)
rls = dict(forgetting=0.995, P0=10.0)
makers = {
    "fixed model": lambda m: FuzzyMPC(m, **settings),
    "adaptive": lambda m: AdaptiveFuzzyMPC(m, **rls, **settings),
    "adaptive + prior knowledge": lambda m: AdaptiveFuzzyMPC(
        m, **rls, constraints=prior, **settings
    ),
}
r = np.repeat([15.0, 25.0, 40.0, 30.0, 20.0, 35.0, 25.0, 45.0], 75)
x0 = plant.steady_state_state([7.0])
runs = 
for label, make in makers.items():
    # a fresh copy of the identified model for every controller
    m = FuzzyNARX(ts, na=2, nb=1).fit(u_id, y_id)
    plant_k = ValveChange(t_change=3000.0, dt=10.0)
    res = simulate_closed_loop(
        plant_k, make(m), r, x0=x0, u0=[7.0], label=label
    )
    runs.append(res)
    res.info["controller"] = make

```

With the fixed model the controller loses the process (integral squared error after the change 2.776×105); both adaptive controllers recover (2028 and 2045, fig. [14.3]). The difference is in the model: without projection the adapted parameters violate the prior knowledge (stability and gain constraints of all rules, tolerance 10−6) in 38.56 % of the control samples of the whole run, with projection never. The control performance alone would not reveal this; the next disturbance in a poorly excited direction could. The first edition ran this controller on the laboratory rig in real time; here the rig is simulated.

!

Figure 14.3. After the outflow valve is partly closed (dotted line) the controller with the fixed model fails; both adaptive controllers recover, and the grey-box adaptation keeps the model consistent with the prior knowledge.

Constrained recursive identification of fuzzy models is described in [[23](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:prior)]; evolving models, which also adapt the rule base, in Chapter [9](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1860009).

In a nutshell: Adaptive grey-box MPC

- RLS with forgetting adapts the consequents in closed loop; the controller always uses the current model.
- Closed-loop data are poorly exciting: unconstrained estimates drift in undetermined directions.
- Projection onto the prior-knowledge constraints in the metric of the RLS covariance keeps the model physically sound.

### Questions

1.
Why are closed-loop data poorly exciting, and what does this do to the RLS estimate?

2.
Why is the projection computed in the metric of the RLS covariance and not in the Euclidean one?

3.
How would you choose the forgetting factor for a process that drifts slowly over a day, sampled every 10 s?
