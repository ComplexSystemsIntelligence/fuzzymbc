# 7 Identification of block-oriented fuzzy models

> Block-oriented models separate a static nonlinearity from linear dynamics (Section 3.11), which matches the physics of many process units and lets steady-state and dynamic knowledge enter the model separately.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html

## Chapter 7
Identification of block-oriented fuzzy models

Block-oriented models separate a static nonlinearity from linear dynamics (Section [3.11](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-920003.11)), which matches the physics of many process units and lets steady-state and dynamic knowledge enter the model separately. This chapter shows how the two block-oriented fuzzy models of the book are identified. It first explains, on the electrical water heater, why the separation pays off in identification. It then builds the hybrid fuzzy convolution model from steady states and step tests, without any further dynamic data, and the fuzzy Hammerstein model from input–output data, whose parameters enter bilinearly; two algorithms solve this problem, an alternating quadratic program with monotonicity constraints and recursive least squares with a projection. The controllers based on both models follow in Chapter [13](https://complexsystemsintelligence.github.io/fuzzymbc/book/13-control-with-block-oriented-fuzzy.html#x19-24100013).

### 7.1 Why separate statics and dynamics

The water heater. In the electrical water heater of the book (fig. [7.1], Appendix [A.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-273000A.2)), cold water flows through a tube heated by a cartridge, and the outlet temperature is controlled by the heating signal. The steady-state outlet temperature depends nonlinearly on the heating signal, through the characteristic of the power unit, and on the flow rate, which divides the heat among more or less water. The flow rate also changes the dynamics: at high flow the water stays a shorter time in the tube, so the outlet temperature responds faster. A black-box model, a fuzzy NARX model for example, would have to learn all of this from dynamic data that cover every combination of heating signal and flow rate.

![Figure 7.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web50x.svg)

Figure 7.1. The electrical water heater: the heating signaluis the manipulated input, the outlet temperatureTthe controlled output, the flow rateFa measured disturbance that changes both the gain and the speed of the process.

Different information for different blocks. A block-oriented model needs much less, because its two blocks can be identified from different kinds of information (fig. [7.2]). The static block is the steady-state characteristic of the process. It can be measured point by point, after the process has settled, or computed from energy and mass balances, and knowledge about it is easy to state: the temperature rises with the heating signal, it lies between the inlet temperature and the boiling point. The dynamic block, normalized to unit gain, describes only how fast the process responds, and that is governed by residence times, which follow from volumes and flows. The identification problem therefore splits into two simpler problems, each with its own data and its own prior knowledge.

![Figure 7.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web51x.svg)

Figure 7.2. The two parts of the HFCM come from different information: the static part from steady states, the dynamic part from step tests or residence-time knowledge.

### 7.2 Identification of the hybrid fuzzy convolution model

The HFCM ([3.21](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-99002r21)) has two parts that are identified separately [[22](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:hfcm)].

The static part. Steady states (us,d,ys) recorded on a grid of heating signals and flow rates form a table. A zero-order TS model on a Ruspini grid whose peaks are the grid points, with the table entries as consequents, reproduces the table exactly at the grid points and interpolates multilinearly between them. No estimation is needed: the steady-state table is the rule base, and each entry reads “IF the heating signal is ui AND the flow is Fj THEN the outlet temperature is Tij”.

The dynamic part. A small step of the input at an operating point gives a step response S(k). Its differences are the impulse response, and dividing them by the gain K=S(∞) gives the normalized impulse response

| hj=S(j)−S(j−1)K,∑jhj=1, | (7.1) |
|---|---|

which describes only the shape of the response. If the normalized responses coincide for steps at different heating signals but differ for different flow rates, the dynamics depend on the flow only, and the flow is the scheduling variable of the dynamic part. Rather than storing a table of impulse responses for every flow, a parametric residence-time density is fitted at each operating point. For two mixed volumes in series it is the gamma-type density

| hj∝p2tje−ptj,tj=jTs, | (7.2) |
|---|---|

whose single parameter p is the inverse of the time constant of each volume. The parameter is then related to the scheduling variable by a simple law, for a flow-driven process a power law p=pa(F∕F0)pb; a plug flow would give pb=1.

### 7.3 Identification of the fuzzy Hammerstein model

A bilinear problem. The fuzzy Hammerstein model ([3.20](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-98002r20)) writes the output as

| y(k)=∑i=1naaiy(k−i)+∑j=1nb∑l=1Lbjdlμl(u(k−nd−j+1)). | (7.3) |
|---|---|

It is linear in the autoregressive parameters ai, but the static values dl and the input parameters bj appear as products: the model is bilinear in its parameters, and least squares does not apply directly. Two algorithms are used [[21](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:fh)].

The bilinearity has a simple meaning: the model output does not change if the linear part is multiplied by a number s and the static part divided by it, bj→sbj, dl→dl∕s. The scaling is fixed by normalizing the linear part to unit static gain, ∑ ⁡jbj=1−∑iai, which also makes the static values the steady-state outputs of the process at the cores of the input sets, the quantities about which knowledge is easiest to state.

Alternating optimization. For fixed static values dl the intermediate signal v(k)=∑ ⁡lμl(u(k))dl is known, and the linear part is an ordinary ARX regression in (ai,bj) on y and v. For fixed dynamics the model is linear in the static values: the regressors are the filtered memberships ∑ ⁡jbjμl(u(k−nd−j+1)), and the dl follow from a quadratic program with linear constraints for monotonicity, dl≤dl+1, and for physical bounds. The two steps alternate until the error stops decreasing (algorithm [7.1]); each step cannot increase the error, so the iteration converges. Convergence is slow along the scaling direction, which the final normalization to unit static gain removes.

Recursive least squares with projection. Writing cjl=bjdl makes the model linear in (ai,cjl), an over-parameterized model with na+nbL parameters that recursive least squares estimates. The estimate does not have the product structure: the matrix [cjl] is not of rank one. It is projected onto the bilinear manifold cjlc0r=c0lcjr in the metric of the RLS covariance, by Gauss–Newton iterations on the linearized constraints, the nonlinear counterpart of the projection ([4.13](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-123001r13)). The covariance also takes care of the directions that the data leave undetermined: with Ruspini memberships, adding a constant to all c1l and subtracting it from all c2l does not change the output, and the projection moves the estimate along such directions first.

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web52x.svg)

In fuzzymbc.HFCM(static, irm, n_irm, dt) combines a static TS model with an impulse-response model (GammaIRM, FirstOrderIRM, TabulatedIRM); fit_gamma_irm fits ([7.2]) to a measured normalized response; the class FuzzyHammerstein identifies the FH model with the option method set to "alternating" or "projection". 

Example 7.1: The HFCM of the water heater (first edition, Example 4.11)

Step tests on the simulated heater at five heating signals and constant flow give identical normalized impulse responses; at five flow rates they differ (fig. [7.3]). The gamma density ([7.2]) is fitted at each flow and its parameter is related to the flow; the static part is the 7×5 table of steady states of the first edition:

```
# dynamic part: a gamma-type IRM fitted at five flow rates ...
flows = [50.0, 60.0, 70.0, 80.0, 90.0]
p_fit = [fit_gamma_irm(normalized_irm(0.45, F)[1], dt) for F in flows]
# ... and its parameter scheduled by the flow: p = pa (F/70)^pb
law = lambda F, a, b: a * (F / 70.0) ** b
, _ = curve_fit(law, flows, p_fit, p0=[0.06, 0.5])
irm = GammaIRM(p=lambda d: pa * (d[0] / 70.0) ** pb)  # d = [F]
# static part: the table of steady states on a Ruspini grid
st = load_water_heater_steady_states()
parts = [
    Partition.ruspini(st.u, name="u_s"),
    Partition.ruspini(st.F, name="F"),
]
UU, FF = np.meshgrid(st.u, st.F)
grid = np.column_stack([UU.ravel(), FF.ravel()])
static = TSModel(antecedent=RuleAntecedent(parts), order=0)
static.fit(grid, st.T_out.ravel())
hfcm = HFCM(static, irm, n_irm=N, dt=dt)
print(f"p(F) = {pa:.4f} (F/70)^{pb:.3f}")

```

The fitted law is p(F)=0.08312(F∕70)0.2021: the response becomes faster with the flow, but much less than in proportion to it, because the heat capacities of the heating cartridge and of the tube wall, which the simulator models, slow the response independently of the flow. Without any further dynamic data, the HFCM follows the process in free run under simultaneous changes of the heating signal and of the flow rate with an RMSE of 1.085°C (fig. [7.4]).

!

Figure 7.3. At constant flow the normalized impulse responses coincide for every heating signal (a); they depend on the flow rate (b), which the fitted residence-time density reproduces (dotted).

!

Figure 7.4. The HFCM, built from steady states and step tests, predicts the outlet temperature in free run under changing heating signal and flow rate.



Example 7.2: The fuzzy Hammerstein model of the water heater (first edition, Examples 4.12–4.13)

Six triangular sets on the heating signal and a second-order linear part with a dead time of three samples are identified from the data of the first edition, by both algorithms:

```
orders = dict(na=2, nb=2, nk=3)
# monotone static part with bounds on the steady-state values
qp = dict(method="alternating", monotone="increasing", d_bounds=(10, 50))
models = {
    "alternating (QP)": FuzzyHammerstein(cores, **orders, **qp),
    "RLS + projection": FuzzyHammerstein(
        cores, **orders, method="projection"
    ),
}
for name, m in models.items():
    m.fit(u, y)
    print(f"{name}: a = {m.a_.round(4)}, b = {m.b_.round(4)}")
    print(f"   d = {m.d_.round(2)}")
G = models["alternating (QP)"]._d_constraints().A
print("constraint matrix of the static part (G d <= h):")
print(G)

```

The monotonicity constraints are the differences of neighboring static values, dl−dl+1≤0, the rows of the printed matrix. Both algorithms give practically the same model. Its static characteristic matches the steady states of the process with an RMS error of 0.2889°C, and the free-run RMSE on the identification data is 0.1052°C (fig. [7.5]): ten parameters (L=6 static values, na=nb=2) describe the heater over its whole range of heating signals.

!

Figure 7.5. The static part of the fuzzy Hammerstein model is the steady-state characteristic of the heater (a); the model follows the data in free run (b).

Block-oriented models within the general landscape of nonlinear system identification are surveyed in [[20](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@schoukens:2019)].

In a nutshell: Block-oriented identification

- Statics and dynamics come from different information: steady states (measured or from balances) and step tests or residence times.
- HFCM: the steady-state table is the rule base; the normalized impulse response is a residence-time density scheduled by the measured disturbance.
- FH: bilinear in the parameters; alternating least squares and QP with monotonicity, or RLS on the over-parameterized model with projection onto the product structure.
- Unit static gain of the linear part makes the static block the steady-state characteristic, where knowledge is easiest to state.

### Questions

1.
Why do normalized impulse responses coincide for different heating signals at constant flow, but not for different flows?

2.
Explain the scaling ambiguity of the fuzzy Hammerstein model and how normalization removes it.

3.
Which parameters of the fuzzy Hammerstein model would you constrain if you knew that the outlet temperature rises with the heating signal?
