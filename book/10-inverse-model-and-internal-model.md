# 10 Inverse-model and internal model control

> Part III designs controllers. Fuzzy logic enters control in two ways, and this chapter starts by contrasting them. A rule-based fuzzy controller writes the operator’s strategy directly as rules, without a model of the process;

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html

## Chapter 10
Inverse-model and internal model control

Part III designs controllers. Fuzzy logic enters control in two ways, and this chapter starts by contrasting them. A rule-based fuzzy controller writes the operator’s strategy directly as rules, without a model of the process; the fuzzy PI controller is the classical example, and it is shown in the loop first. A model-based controller uses a fuzzy model of the process, identified as in Part II, to compute the input; the rest of the book follows this way. The most direct use of a model is to invert it, so that the input is computed which brings the predicted output to the desired value. The chapter explains when the inverse is a good controller and when it is not (dead time, unstable inverses, saturation), how a reference trajectory makes it gentle, and how the internal model control (IMC) structure turns it into a robust feedback controller without steady-state offset. The examples control a liquid level and the pH process. Inverse control is also the starting point of predictive control: Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011) replaces the one-step inversion by an optimization over a horizon.

### 10.1 Rule-based fuzzy control: the fuzzy PI controller

Rules instead of a model. The first fuzzy controllers, Mamdani’s steam engine controller of 1974 and the cement kiln controllers that followed, did not use a model of the process at all [[6](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@mamdani:1975)]. They wrote down how an experienced operator acts: “if the error is large and positive and it is still growing, open the valve a lot”. The most common form uses two inputs, the control error e(k)=r(k)−y(k) and its change Δe(k)=e(k)−e(k−1), and one output, the change of the manipulated variable Δu(k). With three terms on each input (negative, zero, positive) and five on the output (negative big to positive big), the nine rules of the diagonal rule table (table [10.1]) say that the input should change in proportion to the sum of the error and its change: “IF e is positive AND Δe is zero THEN Δu is positive small”.

Table 10.1. The diagonal rule table of the fuzzy PI controller: the consequentΔufor each combination of the error and its change.

|  | Δenegative | Δezero | Δepositive |
|---|---|---|---|
| enegative | NB | NS | ZE |
| ezero | NS | ZE | PS |
| epositive | ZE | PS | PB |

The controller in the loop. Scaling factors map the physical signals to the universes of the fuzzy sets, [−1,1] here, and the output back to physical units (fig. [10.1]):

| Δu(k)=KΔuf(Kee(k),KΔeΔe(k)),u(k)=u(k−1)+Δu(k), | (10.1) |
|---|---|

where f is the static map of the fuzzy rule base, its control surface. Because the output is the change of the input, the controller is in velocity form, like the discrete PI controller ([1.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/01-control-models-and-fuzzy-systems.html#x5-18003r2)). Along the diagonal of the scaled inputs the diagonal rule table with Ruspini sets and centroid defuzzification is approximately linear, f(x1,x2)≈(x1+x2)∕2; exactly so at the peaks of the sets, within some 30 % between them, where the min–max inference bends the surface (fig. [10.3]). With this approximation the fuzzy controller behaves like a PI controller with

| KP=12KΔuKΔe,KPTsTi=12KΔuKe. | (10.2) |
|---|---|

Away from the origin the rule table makes it nonlinear: errors beyond the span of the scaled error are all “positive”, so the integral action saturates, and a different rule table or non-uniform sets would give a gain that changes with the error. The scaling factors are the tuning knobs; the rules shape the nonlinearity.

![Figure 10.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web57x.svg)

Figure 10.1. The fuzzy PI controller in the loop. The scaled error and its change enter the rule base; its output, scaled, is the change of the input, which the summation1∕(1−q−1)turns into the input. No model of the process is used.



Example 10.1: A fuzzy PI controller for a liquid level

The rules of table [10.1] are evaluated with the Mamdani inference of Chapter [2](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-420002): minimum conjunction and implication, maximum aggregation and centroid defuzzification. Its control surface (fig. [10.3]) follows a plane at the peaks of the sets and bends between them; the mean-of-maximum defuzzification turns it into a staircase. The controller then controls the level of the tank of Appendix [A.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-275000A.4) (fig. [10.2]):

![Diagram](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web58x.svg)

Figure 10.2. The liquid level tank: the inflow is the input, the level the output.

```
labels = ["negative", "zero", "positive"]
e = LinguisticVariable.ruspini("e", [-1, 0, 1], labels=labels)
de = LinguisticVariable.ruspini("Δe", [-1, 0, 1], labels=labels)
peaks = {"NB": -1, "NS": -0.5, "ZE": 0, "PS": 0.5, "PB": 1}
du = LinguisticVariable(
    "Δu", [Triangular(p - 0.5, p, p + 0.5, label=t) for t, p in peaks.items()]
)
# diagonal rule table: Δu grows with e + Δe
out = {-2: "NB", -1: "NS", 0: "ZE", 1: "PS", 2: "PB"}
lev = {"negative": -1, "zero": 0, "positive": 1}
table = lambda t: Term(out[lev[t["e"]] + lev[t["Δe"]]])
rules = RuleBase.grid({"e": labels, "Δe": labels}, table)
fis = FuzzySystem([e, de], rules, output=du, inference=Inference())

```

!

Figure 10.3. The control surface of the fuzzy PI controller,Δu=f(e,Δe)on the scaled universes, with centroid (a) and mean-of-maximum (b) defuzzification. The script plot_03_fuzzy_pi_surface.py also draws the four inference steps for one input.

The scaling factors are chosen by ([10.2]) so that near the set point the controller has the gains of the linear PI controller tuned for the low level region (

K=0.6

,

Ti=60

s), and both are simulated with the same set-point changes:

```
tank = LiquidLevelTank()
K, Ti = 0.6, 60.0
# near zero f(x1, x2) ~ (x1 + x2) / 2, so match K and K Ts / Ti
Ke = 0.02  # errors beyond 50 cm count as ’positive’
Kdu = 2 * K * tank.dt / Ti / Ke
Kde = 2 * K / Kdu
controllers = {
    "linear PI": PIController(K=K, Ti=Ti, dt=tank.dt, u_min=0, u_max=15),
    "fuzzy PI": FuzzyPIController(fis, Ke, Kde, Kdu, u_min=0, u_max=15),
}
r = np.repeat([10.0, 15.0, 10.0, 60.0, 90.0, 95.0], 60)
results = {}
for name, ctrl in controllers.items():
    res = simulate_closed_loop(LiquidLevelTank(), ctrl, r, x0=[10.0])
    results[name] = res
    print(f"{name:10s} ISE = {res.ise[0]:9.1f}")
print(f"scaling factors: Ke = {Ke}, Kde = {Kde:.3f}, Kdu = {Kdu:.3f}")

```

With Ke=0.02, errors beyond 50 cm saturate the rule base, KΔe=0.1200 and KΔu=10.00. The two controllers behave almost alike (ISE 9886 for the linear and 10639 for the fuzzy PI controller, fig. [10.4]): in the large step from 10 to 60 cm both drive the inflow to its bound, and in the small steps the fuzzy controller works near the center of its surface, where its gains are close to those of the PI controller. The rule-based controller encodes a strategy, not knowledge about the process: it cannot know that the tank becomes slower at high levels. The model-based controllers of the following sections can.

!

Figure 10.4. A fuzzy PI controller and a linear PI controller with the same small-signal gains control the level of the tank; both are tuned for the low level region.

### 10.2 Model-based control

A model-based controller replaces the operator’s rules by a model of the process. Every model-based controller of this part combines the same ingredients (fig. [10.5]): a model that predicts the effect of the inputs, a reference trajectory that says how fast the output should approach the set point, a feedback mechanism that corrects for model errors and disturbances, and a computation that determines the input, either by inversion (this chapter) or by optimization (Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011)). The structures of fig. [1.11](https://complexsystemsintelligence.github.io/fuzzymbc/book/01-control-models-and-fuzzy-systems.html#x5-33001r11) differ in how these ingredients are arranged. The tuning parameters then have a physical meaning, the speed of the reference trajectory and the robustness of the feedback, instead of scaling factors, and a change of the process is handled by changing the model.

![Figure 10.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web59x.svg)

Figure 10.5. The ingredients of model-based control. Inverse-model control computes the input by inverting the model one step ahead; predictive control by optimizing over a horizon.

### 10.3 Inverse-model control

The one-step inverse. Consider a fuzzy NARX model with dead time nd=1, written for the next sample:

| ŷ(k+1)=f(y(k),…,y(k−na+1),u(k),u(k−1),…). | (10.3) |
|---|---|

At time k all arguments except u(k) are known. Choosing u(k) so that the predicted output equals a desired value w(k+1),

| u(k)=f−1(w(k+1);y(k),…,u(k−1),…), | (10.4) |
|---|---|

is inverse-model control. If the model were exact, the output would be equal to w(k+1) at the next sample: a one-step deadbeat controller. The inverse is computed as in Section [2.11](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-600002.11): exactly for Delaunay (MMF) and Ruspini models, which are piecewise linear in u(k), numerically for others; the solution closest to the current input is chosen when several exist, and the input is limited to its range.

The reference trajectory. Asking for w(k+1)=r after a set-point change demands an arbitrarily large input move. A reference trajectory prescribes instead a smooth approach,

| w(k+1)=αw(k)+(1−α)r(k),0≤α<1, | (10.5) |
|---|---|

so that with an exact model the closed loop behaves like a first-order system with the pole α: α=0 is deadbeat, α close to one is slow and gentle. The filter coefficient is the main tuning knob of inverse-model control, a direct specification of the closed-loop speed (fig. [10.6]).

![Figure 10.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web60x.svg)

Figure 10.6. Inverse-model control. The reference filter sets the desired next output; the inverse model computes the input that the model predicts to reach it from the current regressor of measured outputs and past inputs.

Limits of the inverse. The inverse is a good controller only if three conditions hold.

- Dead time. With a dead time of nd samples the input u(k) first affects y(k+nd), so the model must be inverted for y(k+nd), which requires a prediction of the outputs up to k+nd−1 by the model. Long dead times make the controller rely on long open-loop predictions.
- Stable inverse. The inverse of a linear model has the zeros of the model as its poles; a model with zeros outside the unit circle (a non-minimum-phase model, for example with an inverse response) has an unstable inverse, and the input grows without bound. Fuzzy models of such processes need predictive control, which does not invert the model one step ahead.
- Invertibility. The model must be monotone in u(k) over the operating range, a property prior knowledge should enforce (Chapters [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) and [6](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1500006)). Where the process gain is very small, the inverse demands very large inputs and saturates.

### 10.4 Internal model control

The inverse of ([10.4]) uses measured outputs in the regressor, so it is already a feedback controller, but it does not correct for model errors: if the model gain is 10% too high, the output stays 10% away from the set point. Internal model control [[46](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@garcia:1982)] adds a parallel model and uses the model error as feedback (fig. [10.7]).

![Figure 10.7](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web61x.svg)

Figure 10.7. Inverse-model control in the internal model control structure. The model runs in parallel with the process; the filtered difference between their outputs corrects the target of the inversion.

For a first-order model the IMC law reads

w(k+1)=αw(k)+(1−α)r(k),(10.6)ef(k)=γef(k−1)+(1−γ)(y(k)−ŷ(k)),(10.7)u(k)=f−1(w(k+1)−ef(k);ŷ(k),…),(10.8)

where ŷ is the output of the internal model driven by the same input, and α, γ are the coefficients of the reference and the error filter.

Properties. For linear systems, IMC has three properties that explain its success [[46](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@garcia:1982)], and they carry over to fuzzy models in the following sense.

- Exact model, no disturbance: the model error is zero, the feedback path is inactive, and the closed loop is the inverse in open loop: the output follows the reference trajectory. Stability then requires a stable process and a stable inverse.
- Zero offset: for a constant disturbance or a constant model error, the filtered error ef converges to the steady-state error, and the target is shifted until the output equals the set point. The controller has integral action without an integrator.
- Robustness: the error filter limits how fast model errors are fed back; a slower filter makes the loop more robust against model errors, at the price of slower disturbance rejection.

With a linear first-order model the IMC law is a PI controller; with a nonlinear model it is a nonlinear controller whose gain follows the process gain. When the model error grows large, as at the limits of the identified range, it is the error feedback that keeps the loop working, which is why IMC is a natural companion of models built with prior knowledge.

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web62x.svg)

In a nutshell: Inverse-model and internal model control

- One-step inversion of the model gives a deadbeat controller; a reference trajectory sets the closed-loop speed.
- The inverse must exist and be stable: monotone model, short dead time, minimum-phase behavior.
- IMC feeds back the filtered model error: no offset for constant disturbances and model errors, robustness set by the error filter.
- A rule-based fuzzy PI controller encodes a control strategy; its scaling factors set its gains; it uses no process knowledge.

In fuzzymbc.InverseModelController(model, reference_filter, error_filter, u_min, u_max) implements algorithm [10.1] for every model with an invert method; FuzzyPIController implements ([10.1]); simulate_closed_loop runs any controller against a process simulator. 

Example 10.2: Inverse-model control of a liquid level (first edition, Example 5.2)

The level of the tank of example [10.1] is now controlled by the inverse of a 5×5 fuzzy NARX model in the IMC structure, in two regions where the process gain and time constant differ by a factor of three:

```
names = dict(output_names=["h"], input_names=["F"])
model = FuzzyNARX(TSModel(n_sets=[5, 5], order=1), na=1, nb=1, **names)
model.fit(u_id, y_id)
# set-point changes in the low and in the high region
r = np.repeat([10.0, 15.0, 10.0, 90.0, 95.0, 90.0], 60)
ctrl = InverseModelController(
    model, reference_filter=0.2, error_filter=0.5, u_min=0, u_max=15
)
res_inv = simulate_closed_loop(
    LiquidLevelTank(), ctrl, r, x0=[10.0], label="inverse fuzzy model (IMC)"
)

```

The integral squared errors are sums of e2(k) over the samples of each region, the large 10 cm→90 cm transition excluded (samples 0–179 and 240–359). In the low region the inverse-model controller (ISE 57.21) matches the PI controller tuned for that region (56.76); in the high region the PI controller is somewhat slower (57.86), while the inverse model adapts its gain automatically (53.80, fig. [10.8]). The difference is moderate because the large set-point change drives the inflow to its bound, where both controllers act alike. First-order consequents were used: with the zero-order rules of the first edition the same 25 rules describe the square-root nonlinearity much worse.

!

Figure 10.8. The inverse-model controller keeps its performance in both operating regions; the PI controller tuned in the low region is slightly slower in the high one.



Example 10.3: MMF-model based IMC of the pH process (first edition, Example 5.1)

The three Delaunay models of example [6.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-159013r3), refitted with the regressor order of the NARX models, and a linear ARX model are inverted in the IMC structure to control the pH reactor (fig. [A.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-272001r1)):

```
# NARX regressor [pH(k-1), F(k-1)]: y is index 0, u is index 1
base = FuzzyNARX(MMFModel(n_nodes=25), na=1, nb=1).fit(u, y)
models = {"Model 1: data only": base}
cases = [
    ("Model 2: monotone + stable", False),
    ("Model 3: + gain constraints", True),
]
for name, gain in cases:

    def cons(mod, g=gain):
        return stability_gain_constraints(
            mod, Fs, pHs, u_index=1, y_index=0, gain_constraints=g
        )

    mmf = MMFModel(n_nodes=25, nodes=base.model_.nodes_, constraints=cons)
    models[name] = FuzzyNARX(mmf, na=1, nb=1).fit(u, y)
# a linear model: one rule that is always active
always = Partition.trapezoids([(-np.inf, -np.inf, np.inf, np.inf)])
linear = TSModel(antecedent=RuleAntecedent([always]), estimation="global")
models["linear model (IMC = PID)"] = FuzzyNARX(linear, na=1, nb=1).fit(u, y)

r = np.repeat([7.0, 9.0, 8.0, 10.0, 7.5, 8.5], 210)[:1250]
results = 
for name, m in models.items():
    ctrl = InverseModelController(
        m, reference_filter=0.6, error_filter=0.6, u_min=512.0, u_max=525.0
    )
    plant = PHProcess(u_min=512.0, u_max=525.0)
    x0 = plant.steady_state_state([515.0])
    res = simulate_closed_loop(plant, ctrl, r, x0=x0, label=name)
    results.append(res)
    print(f"{name:32s} ISE = {res.ise[0] * plant.dt:7.2f}")

```

The integral squared errors over 250 min of set-point changes are 7.271 for the data-only model, 6.256 with monotonicity and stability, 6.336 with the additional gain constraints, and 32.87 for the linear model (fig. [10.9]). Both models with prior knowledge control better than the data-only model, and every fuzzy model is far better than the linear one, whose single gain is wrong almost everywhere on the titration curve. (In the first edition the third model was slightly the best; here the second and the third are practically equal.) The control performance is the most relevant validation of a model built for control.

!

Figure 10.9. IMC with the inverse of the MMF model with prior knowledge follows the pH set points; the IMC with a linear model (a PID-type controller) oscillates where the process gain is high and is slow where it is low.

IMC is reviewed by Garcia and Morari [[46](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@garcia:1982)]. Inverse-model based control with Delaunay models is developed in [[40](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2001:mmf)], adaptive versions of inverse fuzzy model control in the first edition [[1](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2003)].

### Questions

1.
Derive ([10.2]) from the linear approximation f(x1,x2)≈(x1+x2)∕2 and the velocity-form PI controller.

2.
With an exact model and α=0.8, how many samples does the output need to reach 95% of a set-point step?

3.
Why does IMC remove the offset caused by a 10% gain error of the model? Follow the signals in fig. [10.7] at steady state.

4.
A process has a dead time of five samples. What must the inverse-model controller predict, and what happens to its robustness?

5.
Why is a non-monotone model a problem for inverse control but not necessarily for predictive control?
