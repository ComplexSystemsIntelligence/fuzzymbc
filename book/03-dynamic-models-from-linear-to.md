# 3 Dynamic models: from linear to fuzzy

> A controller acts on a process that has memory: its output depends not only on the present input but on the past.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html

## Chapter 3
Dynamic models: from linear to fuzzy

A controller acts on a process that has memory: its output depends not only on the present input but on the past. This chapter builds, step by step, the models that describe such behavior in sampled time, and leads from the simplest linear model to the dynamic fuzzy models used in the rest of the book. It starts with sampling, delays and the regressor vector, describes a linear process by its impulse and step responses, its gain and its time constant, and introduces the FIR and ARX models and their relatives. It then explains the two ways in which a model is used, one-step-ahead prediction and simulation, which correspond to the NARX and NOE model types. The second half turns to nonlinear processes: operating points, linearization, poles and stability, the state-space form, and multivariable models. Local linear models at different operating points are the bridge to fuzzy models: a dynamic fuzzy model is a set of local linear models blended along the scheduling variables. The chapter closes with the block-oriented models, Hammerstein and Wiener structures and their fuzzy versions, and with multivariable fuzzy models.

### 3.1 Sampled signals, delays and the regressor

Industrial controllers are digital. They measure the output at regular instants t=kTs, k=0,1,2,…, where Ts is the sampling time, compute a new input and hold it constant until the next sample (a zero-order hold). The controller therefore sees the process as a map between two sequences of numbers, u(k) and y(k) (fig. [3.1]), and a discrete-time model describes exactly this map.

![Figure 3.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web22x.svg)

Figure 3.1. Sampling and holding. The controller holds the input constant over a sampling period (zero-order hold, ZOH) and sees the output only at the sampling instants; a discrete-time model describes the relation between the two sequences.

Delays. The backward shift operator q−1 delays a sequence by one sample: q−1y(k)=y(k−1), and q−dy(k)=y(k−d). Two kinds of delay appear in process models. A dynamic lag means that the output depends on several past values, because the process stores mass or energy. A dead time (transport delay) means that the input acts only after a fixed time: a change of the heating power reaches the outlet thermometer only when the heated water has flowed there. In sampled time the dead time is a number of samples nd; the earliest input that affects y(k) is u(k−nd). Because the hold and the sampler already introduce one sample of delay, nd≥1 for every physical process.

The regressor. A chain of unit delays stores the past values that a model needs (fig. [3.2]). Stacking them gives the regressor vector, the input of the model:

| φ(k)=[y(k−1),…,y(k−na),u(k−nd),…,u(k−nd−nb+1)]T. | (3.1) |
|---|---|

The integers na (output order), nb (input order) and nd (dead time) are the model order; choosing them is part of the structure identification (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)). In fuzzymbc the regressors are built by make_regressors(y, u, na, nb, nk), which returns the regressor matrix (one row φ(k)T per sample), the target y(k) and the names of the columns (nk is nd).

![Figure 3.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web23x.svg)

Figure 3.2. Delay chains store the past inputs and outputs; together they form the regressor vectorφ(k), the input of an input–output model.

### 3.2 Linear models: impulse response, gain and time constant

#### The impulse response and the FIR model

A linear, time-invariant process is completely described by its impulse responseh(k): the output at time k after a unit pulse of the input at time zero, when the process was at rest before. Because the process is linear, the response to any input sequence is the superposition of shifted and scaled impulse responses, the convolution

| y(k)=∑l=1∞h(l)u(k−l), | (3.2) |
|---|---|

where h(l)=0 for l<nd. For a stable process the impulse response dies out, so the sum can be truncated after N terms. The result is the finite impulse response (FIR) model

| y(k)=∑l=1Nh(l)u(k−l)+e(k), | (3.3) |
|---|---|

which is linear in its parameters h(1),…,h(N) and is identified by least squares. It needs no past outputs, so it is always stable, and its parameters can be read directly: h(l) is the effect of an input l samples ago. Its price is the number of parameters: N must cover the whole settling time of the process.

#### The step response, the gain and the time constant

The step response S(k) is the output after a unit step of the input, the input that a controller applies most often. Since a step is a sum of pulses, the step response is the cumulative sum of the impulse response, and the impulse response is the difference of the step response:

| S(k)=∑l=1kh(l),h(k)=S(k)−S(k−1). | (3.4) |
|---|---|

Two numbers summarize the step response of most process units.

- The static gain K is the final value of the step response: how much the output changes in steady state per unit change of the input. By ([3.4]) it is also the sum of the impulse response, K=∑ ⁡l≥1h(l). The gain has units (K/W for a heater, cm per l/min for a tank) and its sign says in which direction the output moves.
- The time constant T says how fast the output gets there. For a first-order process the step response reaches 1−e−1≈63% of its final value after one time constant and about 95% after three.



Example 3.1: Impulse and step responses of two process models

Two linear models with unit gain are compared: a first-order model y(k)=0.8y(k−1)+0.2u(k−1) and a second-order model with the poles 0.7 and 0.8, y(k)=1.5y(k−1)−0.56y(k−2)+0.06u(k−1). Their step responses are computed, and the impulse responses as their differences:

```
first = ARXModel(
    A=np.array([[[0.8]]]), B=np.array([[[0.2]]]), c=np.zeros(1), nk=1
)
second = ARXModel(
    A=np.array([[[1.5]], [[-0.56]]]),
    B=np.array([[[0.06]]]),
    c=np.zeros(1),
    nk=1,
)
n = 30
for name, m in (("first order", first), ("second order", second)):
    S = np.ravel(m.step_response(n))  # S(1), ..., S(n)
    h = np.diff(
        np.concatenate([[0.0], S])
    )  # impulse response h(k) = S(k) - S(k-1)
    print(
        f"{name}: poles {np.round(m.poles.real, 3)}, "
        f"gain K = {m.dcgain[0, 0]:.3f}, "
        f"sum of h = {h.sum():.3f}, S(n) = {S[-1]:.3f}"
    )
T63 = -1 / np.log(0.8)  # time constant of the first-order model, in samples
# FIR approximation of the second-order model with N coefficients
S2 = np.ravel(second.step_response(n))
h2 = np.diff(np.concatenate([[0.0], S2]))
fir = {
    N: np.cumsum(np.where(np.arange(1, n + 1) <= N, h2, 0.0))
    for N in (5, 10, 20)
}

```

The impulse response of the first-order model jumps to 0.2 and decays geometrically, h(k)=0.2⋅0.8k−1; that of the second-order model starts small and peaks later, the signature of two lags in series (fig. [3.3]a). Both impulse responses sum to one, and both step responses rise to the static gain K=1 (panel b). The first-order model reaches 63% of the gain after T=−1∕ln ⁡0.8=4.481 samples, its time constant. Panel (c) approximates the second-order model by FIR models: with N=5 coefficients the step response stops at 0.4489, with N=10 at 0.7818, with N=20 at 0.9734; an FIR model needs as many coefficients as the process needs samples to settle.

!

Figure 3.3. Impulse response (a) and step response (b) of a first-order and a second-order model with unit gain; the gain is the final value of the step response and the sum of the impulse response. (c) FIR models withNcoefficients reproduce the step response only forNsamples.

#### The ARX model and its relatives

Instead of many impulse-response coefficients, a process with a few energy or mass stores is described more economically by a few past outputs. The ARX model (AutoRegressive with eXogenous input) expresses the output as a weighted sum of past outputs and inputs plus noise:

| y(k)=a1y(k−1)+⋯+anay(k−na)+b1u(k−nd)+⋯+bnbu(k−nd−nb+1)+e(k), | (3.5) |
|---|---|

where e(k) is white noise. With the polynomials A(q)=1−a1q−1−⋯−anaq−na and B(q)=b1+b2q−1+⋯+bnbq−nb+1 it reads

| A(q)y(k)=B(q)q−ndu(k)+e(k). | (3.6) |
|---|---|

Written with the regressor ([3.1]) and the parameter vector 𝜃=[a1,…,ana,b1,…,bnb]T, it is a linear regression, y(k)=φ(k)T𝜃+e(k), and its parameters are estimated by ordinary least squares (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)). This simplicity is the reason why ARX structures, and their fuzzy generalization, dominate identification for control. A first-order ARX model y(k)=ay(k−1)+bu(k−1) has the impulse response h(k)=bak−1 and the step response S(k)=b1−a(1−ak): it rises monotonically, for 0<a<1, towards the gain K=b∕(1−a). If it is the sampled version of a continuous first-order system with time constant T, then a=e−Ts∕T; the closer a is to one, the slower the response. In general, replacing q by the complex variable z in ([3.6]) without noise gives the transfer functionG(z)=B(z)z−nd∕A(z), and the static gain is K=G(1)=∑ ⁡jbj∕(1−∑iai).

The ARX model assumes that the noise enters the process through the same dynamics 1∕A(q) as the input. Other assumptions give the other members of the family [[14](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@ljung:1999)] (fig. [3.4], table [3.1]):

- FIR: y(k)=B(q)q−ndu(k)+e(k) with a long B, no output feedback.
- ARMAX: A(q)y(k)=B(q)q−ndu(k)+C(q)e(k); the noise is colored by a moving average C(q).
- Output error (OE): y(k)=B(q)F(q)q−ndu(k)+e(k); the noise is added to the output and does not pass through the dynamics: it describes measurement noise.
- Box–Jenkins (BJ): y(k)=B(q)F(q)q−ndu(k)+C(q)D(q)e(k); independent dynamics for input and noise.

![Figure 3.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web24x.svg)

Figure 3.4. Linear model structures differ in how the noiseeenters. In ARX and ARMAX models the noise passes through the process dynamics1∕A; in output-error and Box–Jenkins models the noise-free outputy0is computed from the input alone.

Table 3.1. Linear input–output model structures and their nonlinear counterparts.

| linear | regressors of the predictor | nonlinear | estimation |
|---|---|---|---|
| FIR | u(k−nd),… | NFIR | linear least squares |
| ARX | y(k−1),…,u(k−nd),… | NARX | linear least squares |
| ARMAX | y,u, past prediction errors | NARMAX | iterative |
| OE | ŷ(k−1),…(own predictions),u | NOE | nonlinear optimization |
| BJ | own predictions,u, errors | NBJ | nonlinear optimization |

### 3.3 Prediction one step ahead, many steps ahead, and simulation

The second column of table [3.1] already points to the most important practical distinction between model structures: what the model is fed with when it is used. A dynamic model can be run in two configurations (fig. [3.5]).

- One-step-ahead prediction (series-parallel configuration). The regressor is formed from measured past outputs: ŷ(k|k−1)=f(y(k−1),…,y(k−na),u(k−nd),…), the output one step ahead given everything measured up to k−1. Every prediction starts again from measurements, so errors cannot accumulate. This is the predictor of the ARX model, and its nonlinear counterpart is the NARX model; least-squares identification minimizes its error.
- Simulation (parallel configuration, free run). The regressor is formed from the model’s own previous outputs: ŷ(k)=f(ŷ(k−1),…,ŷ(k−na),u(k−nd),…). Only the input sequence and the initial state are needed, and an error made at one step is fed back into the next. This is the predictor of the output-error model, and its nonlinear counterpart is the NOE model.

![Figure 3.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web25x.svg)

Figure 3.5. The two configurations of a dynamic model, with the delays drawn explicitly. (a) In one-step-ahead prediction the delayed measured outputs enter the model, so its errors cannot accumulate (NARX predictor). (b) In simulation the model’s own delayed outputs are fed back; errors accumulate, which reveals whether the model has captured the dynamics (NOE predictor).

Many steps ahead. A predictive controller needs neither of the two in pure form. It stands at time k, knows the measured past, and must predict the output at k+1,k+2,…,k+Hp for a planned sequence of future inputs. The first prediction uses the measured past, exactly as in the series-parallel configuration. From the second step on, no measurements exist yet, and the model must use its own predictions, as in simulation:

| ŷ(k+j\|k)=f(ŷ(k+j−1\|k),…,y(k),y(k−1),…⁡⏟measured,u(k+j−nd),…⁡),j=1,…⁡,Hp, | (3.7) |
|---|---|

where a predicted output is used whenever the measured one is not yet available. This multi-step (or j-step-ahead) prediction is a simulation started from the measured present. It inherits the weakness of simulation: a model whose errors accumulate over a few steps predicts badly over the horizon of the controller. 

Example 3.2: A good one-step fit is not enough

A linear ARX model and a fuzzy NARX model of the Hammerstein system of Appendix [A.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-276000A.5) are identified from the same data and evaluated on validation data in both configurations:

```
Phi, t, _ = make_regressors(
    y_id, u_id, na=1, nb=1
)  # [y(k-1), u(k-1)] -> y(k)
th = np.linalg.lstsq(
    np.column_stack([Phi, np.ones(len(Phi))]), t[:, 0], rcond=None
)[0]
arx = ARXModel([th[0]], [th[1]], th[2])
narx = FuzzyNARX(TSModel(n_sets=[3, 5]), na=1, nb=1).fit(u_id, y_id)

Pv, _, _ = make_regressors(y_val, u_val, na=1, nb=1)
one_step = {
    "ARX": np.r_[y_val[:1], Pv @ th[:2] + th[2]],  # uses the measured y(k-1)
    "fuzzy NARX": narx.predict(u_val, y_val),
}
simulation = {
    "ARX": arx.simulate(u_val, y0=y_val[:1]),  # uses its own previous output
    "fuzzy NARX": narx.simulate(u_val, y_val[:1]),
}

```

In one-step-ahead prediction the ARX model has an error of 0.02598 and the fuzzy NARX model 1.383×10−3; both curves practically cover the process output (fig. [3.6]a). In simulation the ARX error grows to 0.1748, because the linear model has the wrong gain away from the middle of the range and its errors accumulate, while the fuzzy model stays at 9.74×10−3 (panel b). The measured outputs in the regressor hide the error of the linear model one step ahead; simulation reveals it. Models for control are therefore validated in simulation.

!

Figure 3.6. One-step-ahead prediction (a) and free-run simulation (b) of a linear ARX model and a fuzzy NARX model of the Hammerstein system on validation data. The difference between the models becomes visible only in simulation.

### 3.4 Nonlinear models and operating points

Replacing the linear combination in the ARX model by a nonlinear function gives the NARX model [[15](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@leontaritis:1985)]:

| y(k)=f(y(k−1),…,y(k−na),u(k−nd),…,u(k−nd−nb+1))+e(k), | (3.8) |
|---|---|

or briefly y(k)=f(φ(k))+e(k) with the regressor φ(k) of fig. [3.2]. The function f can be anything that approximates static maps: a polynomial, a neural network, a fuzzy model. The NARX model inherits the strength of the ARX model: for every structure of f that is linear in its parameters, identification is a least-squares problem in the regressors computed from measured data. Its nonlinear relatives are defined like the linear ones (table [3.1]): NFIR without past outputs, NOE with the model’s own past predictions in the regressor, NARMAX with past prediction errors [[16](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@sjoberg:1995)]. Where does the nonlinearity of f show itself? A process described by ([3.8]) has a nonlinear steady state, so its gain depends on the operating point, and its dynamics, time constants and damping, may also depend on the operating point. The rest of this section makes these statements precise.

#### Steady states

An operating point (equilibrium, steady state) is a pair (us,ys) that the process keeps forever when the input is held at us. At equilibrium all past outputs equal ys and all past inputs equal us, so for a NARX model the operating point solves

| ys=f(ys,…,ys,us,…,us). | (3.9) |
|---|---|

The set of all operating points is the steady-state characteristicys=g(us), the curve of fig. [1.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/01-control-models-and-fuzzy-systems.html#x5-20001r5). Its slope is the static gain at the operating point, K(us)=dg∕dus: for a linear model a single number, for a nonlinear model a function of the operating point.

#### Linearization at an operating point



Near an operating point a smooth nonlinear model behaves like a linear one. To see this, describe the signals by their deviations from the operating point,

| δy(k)=y(k)−ys,δu(k)=u(k)−us, | (3.10) |
|---|---|

and expand f in a Taylor series around the equilibrium regressor φs=[ys,…,ys,us,…,us]T. Since f(φs)=ys by ([3.9]), the constant terms cancel, and keeping the first-order terms gives the local ARX model

| δy(k)=∑i=1naaiδy(k−i)+∑j=1nbbjδu(k−nd−j+1),ai=∂f∂y(k−i)\|φs,bj=∂f∂u(k−nd−j+1)\|φs. | (3.11) |
|---|---|

The coefficients are the partial derivatives of f, the components of its gradient (Jacobian) at φs. The local model is valid for small deviations; how small depends on how curved f is. Linearization can be done at any regressor value, not only at equilibria: a predictive controller linearizes at the current regressor at every sample, and the local model then has an additional constant term. For a fuzzy model the gradient is computed in the Taylor or in the LPV way of Section [2.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-570002.9). 

Example 3.3: Linearizing the Hammerstein system

The Hammerstein test system of the book is y(k)=0.9y(k−1)+0.1f(u(k−1)) with f(u)=3u2−5u+6 on 1≤u≤2. Its operating points follow from ([3.9]): ys=0.9ys+0.1f(us), so ys=f(us). The derivatives are ∂∕∂y(k−1)=0.9 and ∂∕∂u(k−1)=0.1f′(us)=0.1(6us−5), and the local model is

| δy(k)=0.9δy(k−1)+0.1(6us−5)δu(k−1). |
|---|

At us=1 the input coefficient is 0.1 and the gain K=0.1∕(1−0.9)=1; at us=2 the coefficient is 0.7 and the gain K=7. The pole 0.9 is the same everywhere. The process is seven times more sensitive at the upper end of its range than at the lower end, but equally fast: a linear model identified around u=1.5 (gain 4) is wrong by a factor of four at both ends, which is exactly the error that accumulated in the simulation of example [3.2].

#### Poles, stability, gain and time constants

The local ARX model ([3.11]) is described by its transfer function. Its poles are the roots of

| zna−a1zna−1−⋯−ana=0, | (3.12) |
|---|---|

and they determine the character of the local dynamics (fig. [3.7]).

- Stability. The local model is asymptotically stable if all poles lie inside the unit circle, |pi|<1: after a disturbance the deviations decay. A pole outside the circle means that deviations grow; a pole on the circle (for example p=1) means an integrator.
- Speed. A real pole 0<p<1 corresponds to a time constant T=−Ts∕ln ⁡p; the closer p is to one, the slower the mode. The 95 % settling time of a first-order mode is about 3T.
- Damping. A pair of complex poles p=re±iωTs gives an oscillating mode; its damping decreases as r approaches one. Negative real poles give a sign-alternating, “ringing” response, which has no counterpart in a continuous process sampled fast enough and usually indicates a poor model.
- Gain. The static gain of the local model is K=∑ ⁡jbj∕(1−∑iai); for an equilibrium it equals the slope of the steady-state characteristic.

![Figure 3.7](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web26x.svg)

Figure 3.7. Poles of a discrete-time model and the corresponding step responses (same colors). Poles near the origin give fast responses, poles near one slow ones, complex poles oscillations, negative real poles a ringing response; poles outside the unit circle are unstable.



Example 3.4: A tank that slows down when it fills

For a nonlinear process all these properties may change with the operating point. The liquid-level tank of Appendix [A.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-275000A.4), Aḣ=F−ch, has the steady states hs=(Fs∕c)2. Linearizing the outflow, ch≈chs+c2hsδh, gives a first-order system with the gain K=2hs∕c and the time constant T=2Ahs∕c: both grow with the level. At 10 cm the sampled pole is 0.8538, at 80 cm it is 0.9456, and the tank responds about three times slower (fig. [3.8]). A fuzzy NARX model identified from simulated data, with the level as scheduling variable, reproduces the gain and the pole over the range; how its local models are obtained is explained in Section [3.10]:

```
model = FuzzyNARX(TSModel(n_sets=6, antecedent_features=[0]), na=1, nb=1).fit(
    u, h
)  # scheduling on h(k-1)
hs = np.linspace(8, 90, 60)
Fs = c * np.sqrt(hs)  # steady-state inputs
local = [
    model.local_arx_at(np.array([h0, F0]), method="lpv")
    for h0, F0 in zip(hs, Fs, strict=True)
]
pole_model = np.array([arx.poles[0].real for arx in local])
gain_model = np.array([arx.dcgain[0, 0] for arx in local])
pole_true = np.exp(-Ts / (2 * A * np.sqrt(hs) / c))
gain_true = 2 * np.sqrt(hs) / c

```

!

Figure 3.8. Operating-point dependence of the liquid-level tank. (a) Steady-state characteristic. (b) Static gain and (c) pole of the local linear model as functions of the level, analytic and from the local models of a fuzzy NARX model. (d) Normalized step responses of the process at three levels: the higher the level, the slower the response.

#### What a controller needs, and how to specify it

A model for control must be right in the properties the controller uses. These properties also serve as specifications: statements about the process that the model must satisfy, and that Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) turns into constraints of the identification.

- Steady states: known equilibria (from a titration curve, a heat balance) or the sign of the static gain (“the level rises with the inflow”).
- Stability: the process is open-loop stable, so every local model must have its poles inside the unit circle, possibly with a margin: |pi|≤ρ<1.
- Speed: the settling time lies within known bounds, which bounds the poles.
- Non-oscillation: overdamped processes must have real positive poles.
- Gains: bounds on the static gain, or monotonicity of the steady-state characteristic.

### 3.5 State-space form

What a state is. An input–output model computes the next output from a list of past values. The state of a system is the smallest set of numbers that summarizes its past: knowing the state at time k and the inputs from k on is enough to predict the future, and nothing else about the past is needed. For a tank the state is the level, for a heated vessel the temperatures of the water and the wall, for an ARX model the past outputs and inputs in its regressor. The state-space form writes the model as an update of this state,

| x(k+1)=Fx(k)+Gu(k)+f,y(k)=Hx(k), | (3.13) |
|---|---|

where F (the state matrix) says how the state evolves by itself, G how the input pushes it, H how the output is read from it, and f is a constant term (zero for a linear model, nonzero for the affine local models of a fuzzy model).

Why it is needed. Three tasks of the book are easier in state-space form. Multi-step prediction ([3.7]) becomes the repeated application of ([3.13]), which yields the prediction matrices of predictive control in closed form (Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011)). Stability is a property of one matrix: the model is stable when all eigenvalues of F lie inside the unit circle. And state-feedback controllers, such as the parallel distributed compensation of Chapter [15](https://complexsystemsintelligence.github.io/fuzzymbc/book/15-stability-analysis-and-parallel-distributed.html#x21-26000015), are designed on F and G.

From ARX to state space. For an input–output model the natural state consists of the past values in the regressor. Then the state is measured, no observer is needed, and the matrices are obtained by shifting the delay chains (fig. [3.9]). For the second-order model y(k+1)=a1y(k)+a2y(k−1)+b1u(k)+b2u(k−1) the state x(k)=[y(k),y(k−1),u(k−1)]T gives

| [y(k+1)y(k)]⏟x(k+1)=[a1a2b2100]⏟F[y(k)y(k−1)]⏟x(k)+[b10]⏟Gu(k),y(k)=[100]⏟Hx(k). | (3.14) |
|---|---|

The first row is the ARX equation itself; the second row shifts the output delay chain (y(k) becomes the new “previous output”); the third row stores the current input for the next step. The eigenvalues of F are the poles of the ARX model plus a zero for the stored input.

![Figure 3.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web27x.svg)

Figure 3.9. A second-order ARX model drawn with its delays. The outputs of the three delays form the state; the summing point computes the next output from the state and the current input, which is the first row of ([3.14]).



Example 3.5: State space of a second-order model

The model y(k)=1.5y(k−1)−0.56y(k−2)+0.06u(k−1)+0.04u(k−2) is converted by ARXModel.to_ss() and both forms are simulated with the same input:

```
arx = ARXModel(
    A=np.array([[[1.5]], [[-0.56]]]),
    B=np.array([[[0.06]], [[0.04]]]),
    c=np.zeros(1),
    nk=1,
)
F, G, H, f = arx.to_ss()  # x(k+1) = F x(k) + G u(k) + f,  y(k) = H x(k)
print("F =\n", F, "\nG =", G.ravel(), "\nH =", H.ravel())
print(
    "eigenvalues of F:",
    np.round(np.linalg.eigvals(F), 3),
    " poles of the ARX model:",
    np.round(arx.poles, 3),
)
u = np.repeat([0.0, 1.0, 0.5, 1.5], 15)
y_arx = np.ravel(arx.simulate(u[:, None]))
x = np.zeros(F.shape[0])
y_ss = 
for uk in u:  # the state-space recursion
    y_ss.append((H @ x).item())
    x = F @ x + G @ np.atleast_1d(uk) + f
print(
    "largest difference between the two simulations:",
    np.max(np.abs(np.array(y_ss) - y_arx)),
)

```

The state matrix has exactly the structure of ([3.14]), its eigenvalues are the poles 0.8 and 0.7 of the ARX model and a zero, and the two simulations agree to the last digit (largest difference 0). The state-space form is not a different model but a different bookkeeping of the same one.

### 3.6 Multivariable linear models

Processes with several inputs and outputs (MIMO) are modeled with matrix coefficients. The MIMO ARX model with m inputs and q outputs is

| y(k)=∑i=1naAiy(k−i)+∑j=1nbBju(k−nd−j+1), | (3.15) |
|---|---|

where y(k) is the vector of the q outputs and u(k) the vector of the m inputs. The matrices have a simple element-by-element meaning:

- Ai is q×q; its element (l,r) says how the output yr of i samples ago enters the new value of output yl. When the outputs have separate dynamics, the Ai are diagonal.
- Bj is q×m; its element (l,r) says how input ur moves output yl. The diagonal elements describe the “own” effect of each input on its paired output; the off-diagonal elements are the interactions (fig. [3.10]).
- The static gain is a q×m matrix, K=(I−∑ ⁡iAi)−1 ∑jBj: its element (l,r) is the steady-state change of yl per unit change of ur.

![Figure 3.10](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web28x.svg)

Figure 3.10.A two-input two-output process. Each input affects both outputs; the cross termsG12andG21are the interactions a multivariable controller must take into account.



Example 3.6: The matrices of a distillation column

The simplified linear model of the high-purity distillation column of the book (LV configuration, Appendix [A.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-274000A.3)) has the steady-state gain matrix [[17](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@skogestad:1997)]

| K=[0.878−0.864] |
|---|

from the reflux L and the boilup V (columns) to the top and the bottom composition (rows), and a time constant of 75 min for all four channels. Sampled with Ts=1 min it becomes a first-order MIMO ARX model with A1=aI, a=e−1∕75=0.9868, and B1=(1−a)K:

```
K = np.array(
    [[0.878, -0.864], [1.082, -1.096]]
)  # steady-state gains: rows outputs, columns inputs
a = np.exp(-1.0 / 75.0)  # time constant 75 min, Ts = 1 min
column = ARXModel(
    A=np.array([a * np.eye(2)]),
    B=np.array([(1 - a) * K]),
    c=np.zeros(2),
    nk=1,
)
print(
    "A1 =\n", np.round(column.A[0], 4), "\nB1 =\n", np.round(column.B[0], 4)
)
print("static gain matrix:\n", np.round(column.dcgain, 3))
sv = np.linalg.svd(K, compute_uv=False)
print(
    f"singular values {np.round(sv, 3)}, condition number {sv[0] / sv[1]:.0f}"
)
S = column.step_response(
    400
)  # S[k, l, j]: output l after a unit step of input j

```

Every element of B1 can be read: the element (1,1) says that more reflux raises the top purity, the element (2,1) that it also raises the bottom composition, the interaction. The four step responses of fig. [3.11]a show that each input moves both outputs by similar amounts. The consequence appears in panel (b): moving both inputs together barely changes the compositions, moving them in opposite directions changes them a lot. The singular values of K, 1.972 and 0.01391, measure the gains in these two directions; their ratio, the condition number 141.7, says how differently the column responds to differently directed moves. A controller that treats the two loops separately cannot cope with this; Chapter [12](https://complexsystemsintelligence.github.io/fuzzymbc/book/12-multivariable-fuzzy-predictive-control.html#x18-23300012) designs one that can.

!

Figure 3.11. The linear model of the distillation column. (a) The four step responses: each input moves both outputs. (b) Moving the inputs in the same direction (low gain) and in opposite directions (high gain).

### 3.7 From local linear models to fuzzy models

The examples so far show the same picture from several angles: a nonlinear process behaves like a different linear model at every operating point. The tank has a larger gain and a slower pole when it is full; the Hammerstein system a larger gain at the upper end of its input range; the pH reactor an enormous gain near neutrality. Each of these local models can be identified, analyzed and controlled with the linear tools of the previous sections. What is missing is a way to describe how they change, and to move smoothly from one to the next as the operating point changes.

This is exactly what a Takagi–Sugeno fuzzy model offers (fig. [3.12]). Divide the operating range into a few overlapping regions, described by fuzzy sets on the variables that determine the operating point; attach to each region a local ARX model; and blend the local models with the normalized degrees of fulfillment. Each rule then reads “if the process operates in region ithen it behaves like the local ARX model i”. Between the regions the local models are interpolated, so the gain and the poles of the fuzzy model change continuously with the operating point. The fuzzy model is therefore a nonlinear model that is linear locally, and every linear tool of this chapter applies to its rules.

![Figure 3.12](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web29x.svg)

Figure 3.12. From local linear models to a fuzzy model. At every operating point the process behaves like a linear model (the tangents of the steady-state curve, top). Fuzzy sets on the variable that fixes the operating point (middle) select the local ARX models (bottom), and the fuzzy model blends them into one nonlinear dynamic model.

### 3.8 Fuzzy NARX models

A NARX model ([3.8]) needs a static function f of the regressor φ(k). Taking a Takagi–Sugeno model for f gives the fuzzy NARX model (fig. [3.13]):

| ŷ(k)=∑i=1cβi(z(k))(∑j=1naai,jy(k−j)+∑j=1nbbi,ju(k−nd−j+1)+ci). | (3.16) |
|---|---|

The rule consequents are linear in the whole regressor; the antecedents depend on the scheduling vector z(k), a few chosen components of φ(k) or other measured variables. The model is the weighted mean of c affine ARX models, with weights that change with the operating point. Used in the parallel configuration, with its own past outputs in the regressor, the same model is a fuzzy NOE model.

![Figure 3.13](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web30x.svg)

Figure 3.13. The structure of a fuzzy NARX model. The regressor feeds the local ARX models; the scheduling vector, a part of it, decides how the local models are weighted.

### 3.9 Scheduling variables

In the control literature the variables that select the active local model are called scheduling variables, after gain scheduling, where the parameters of a linear controller are scheduled according to the operating point [[18](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@rugh:2000)]. The name can mislead: nothing is scheduled in time. The scheduling variables are the variables along which the nonlinearity of the process is described: the coordinates in which the operating range is divided into regions, each with its own local model.

Definition 3.1 (Scheduling vector). The scheduling vector z(k) of a fuzzy model is the vector of the variables in the rule antecedents. The model is linear in all other variables for fixed z, and its local models change only when z changes.

A regressor can appear in two roles (fig. [3.14]). In the consequents only, the model is linear in it, with a coefficient that depends on the operating point. In the antecedents (and usually also in the consequents), it determines the operating point. If y(k−1) is the only scheduling variable, the model says: “the local dynamics depend on the current level of the output, and nothing else”. With a grid of five terms on one scheduling variable the model has five rules; with all four regressors of a second-order model as scheduling variables it would have 54=625.

![Figure 3.14](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web31x.svg)

Figure 3.14. The two roles of the regressors. The scheduling variable divides the operating range into fuzzy regions (the triangles); in each region the rule holds a complete local ARX model with its own dynamics (the small step responses). Between the regions the local models are interpolated.

How to choose them. The scheduling variables should be the variables that determine the operating point of the process, and as few as possible.

- From physical knowledge. In most processes the operating point is fixed by a few quantities: the level of a tank, the throughput of a unit, the pH of a reactor, the position of a valve. If the nonlinearity is a static input nonlinearity (a valve), the input is the scheduling variable; if the dynamics depend on the state (a level, a temperature), the last output is.
- From the steady state. At equilibrium all lagged outputs are equal, and so are all lagged inputs. Scheduling on several lags of the same signal adds rules that differ only during transients; usually one lag of each signal suffices.
- From data. When knowledge is missing, the scheduling variables can be selected from candidates by comparing models with different choices on validation data, by orthogonal least squares, or by clustering in the product space, which finds the directions of the nonlinearity automatically (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)).

Table [3.2] lists the choices for the case studies of the book. In fuzzymbc the scheduling variables of a FuzzyNARX model are named by their regressors, scheduling=["y(k-1)"], or given as antecedent columns of the static model, TSModel(antecedent_features=[0]).

Table 3.2. Scheduling variables of the case studies of the book.

| process | scheduling variables | reason |
|---|---|---|
| liquid-level tank | levelh(k−1) | outflow∝h: gain and speed depend on the level |
| pH reactor | pH(k−1), base flowF(k−1) | the titration curve: gain depends on the pH |
| water heater | heating signalu(k−1), flow | static power nonlinearity, residence time |
| Hammerstein system | inputu(k−1) | static input nonlinearity |
| distillation column | product impuritiesy1(k−1),y2(k−1) | high purity: gains depend on the compositions |

### 3.10 Rules as local ARX models

Every rule of ([3.16]) is an affine ARX model:

| Ri:if z(k)is Aithen ŷ(k)=∑j=1naai,jy(k−j)+∑j=1nbbi,ju(k−nd−j+1)+ci. | (3.17) |
|---|---|

Collecting the weighted coefficients, the fuzzy NARX model can be written as an ARX model whose parameters depend on the scheduling vector:

| ŷ(k)=∑j=1naa~j(z)y(k−j)+∑j=1nbb~j(z)u(k−nd−j+1)+c~(z),a~j(z)=∑i=1cβi(z)ai,j,… | (3.18) |
|---|---|

This is a quasi-LPV model: a linear model with parameters varying with z, which itself depends on the state. The form ([3.18]) is the LPV linearization of Section [2.10](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-580002.10) applied at the current regressor; it gives the local dynamics of the model directly from its rules.

Local models at any operating point. At a regressor value φ0 the local linear model of the fuzzy NARX model is obtained in one of two ways. The LPV way uses the interpolated rules ([3.18]) with the weights at z0: fast, smooth in z, and meaningful when the consequents were identified locally. The Taylor way uses the gradient of ([3.16]) at φ0, which adds to the coefficients of the scheduling variables the terms ∑ ⁡iyi∂βi∕∂z of ([2.8](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-57004r8)): always the exact tangent of the model. In fuzzymbc, FuzzyNARX.local_arx(y_past, u_past, method) returns the local model at the operating point given by past values and local_arx_at(phi, method) at a regressor; both return an ARXModel with its poles, static gain, step response and state-space form. This is how the gains and poles of fig. [3.8] were computed.

Stability. The local model of a rule is stable if its poles ([3.12]) lie inside the unit circle. The relation between the stability of the rules and of the fuzzy model is subtle. Stability of every rule does not guarantee stability of the fuzzy model, because switching between stable local models can destabilize, and an unstable rule does not imply an unstable model, because the rule may never act alone. Two practical consequences follow. First, an unstable or oscillating rule in a locally identified model of a stable, overdamped process is a warning: the data were not informative in that region, or the scheduling variables are wrong; it is corrected by constraints (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)). Second, a guarantee for the fuzzy model needs a common Lyapunov function for all rules, which Chapter [15](https://complexsystemsintelligence.github.io/fuzzymbc/book/15-stability-analysis-and-parallel-distributed.html#x21-26000015) computes with linear matrix inequalities. 

Example 3.7: A zero-order fuzzy model of the pH process (first edition, Example 3.1)

The pH of the neutralization reactor of Appendix [A.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-272000A.1) is modeled by 24 zero-order rules on a 4×6 grid of the scheduling variables pH(k) and FNaOH(k) (fig. [3.15]), identified by least squares from the data of the first edition:

```
data = load_ph_identification()
X = np.column_stack([data.ph, data.f_naoh])  # [pH(k), F(k)] -> pH(k+1)
static = TSModel(n_sets=[4, 6], order=0, feature_names=["pH(k)", "F(k)"]).fit(
    X, data.ph_next
)
one_step_mse = float(np.mean((static.predict(X) - data.ph_next) ** 2))
model = FuzzyNARX.from_model(
    static, na=1, nb=1, nk=1, y_range=(np.array([6.8]), np.array([10.7]))
)
# FuzzyNARX regressors are [y(k-1), u(k-1)] -> y(k):
# the same mapping, shifted by one sample

```

The one-step prediction error is small (MSE 0.03680 on the identification data, RMSE 0.2364 on new validation data), but the free-run simulation drifts (RMSE 0.5319): around the equivalence point a zero-order grid is too coarse to describe the process gain (fig. [3.16]). This is the lesson of example [3.2] on a real model.

!

Figure 3.15. The 24-rule pH model uses four Ruspini sets onpH(k)and six on FNaOH(k).

!

Figure 3.16. The zero-order grid model predicts the pH one step ahead well but drifts in free run, where the coarse grid cannot follow the steep titration curve.



Example 3.8: Reading the rules of a Hammerstein model (first edition, Examples 3.2 and 4.2)

The Hammerstein system of example [3.3] is modeled with the input as scheduling variable, its consequents identified locally and globally (Section [2.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-570002.9)):

```
plant = HammersteinSystem()
rng = np.random.default_rng(0)
u = rng.uniform(1.0, 2.0, 1000)
y = plant.simulate(u)[:, 0]
ant = RuleAntecedent([Partition.ruspini([1.0, 2.0], name="u(k-1)")])
models = {}
for est in ("local", "global"):
    ts = TSModel(antecedent=ant, antecedent_features=[1], estimation=est)
    models[est] = FuzzyNARX(ts, na=1, nb=1).fit(u, y)
    print(est, "estimation:\n", models[est].model_.describe())
# local estimation with a finer partition:
# the local models approach the tangents
fine = TSModel(
    antecedent=RuleAntecedent(
        [Partition.uniform(1.0, 2.0, 6, name="u(k-1)")]
    ),
    antecedent_features=[1],
)
models["local, 6 rules"] = FuzzyNARX(fine, na=1, nb=1).fit(u, y)

```

Figure [3.17] compares the steady-state characteristic and the gain of the models. The global model is exact in steady state (error 1.269×10−9) and its Taylor gain is exact (error 7.167×10−9), but the gain read from its interpolated rules is off by up to 3.215 (maximal errors on a grid of 39 interior operating points with step 0.025; a finer grid gives slightly different maxima, e.g. 3.217). The local two-rule model has a biased steady state (error 0.3032); with six rules the local models approach the tangents and the LPV gain error falls to 0.4387. The analytic local model of example [3.3], gain 6us−5 and pole 0.9, is the reference against which the rules are read.

!

Figure 3.17. The globally identified model reproduces the steady state exactly, but its rules read as local models give the wrong gain (b); locally identified rules give a meaningful gain that improves with the number of rules, at the price of a steady-state bias between the rules (a).

### 3.11 Block-oriented models

#### The general framework

Many processes contain a static nonlinearity and linear dynamics that can be told apart physically: a valve with a nonlinear characteristic in front of a linear flow system, the heating power of a cartridge that depends nonlinearly on the control signal, a linear mixing process followed by the nonlinear pH equilibrium. Block-oriented models [[19](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@haber:1990), [20](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@schoukens:2019)] build exactly this structure from two kinds of blocks: a static nonlinear mapf(⋅), which has no memory, and a linear dynamic systemG(q), which has memory but no nonlinearity. Connecting them in series in different orders gives the four classical structures of fig. [3.18]. The order of the blocks is a structural assumption about the process, and it decides how the gain and the dynamics change with the operating point.

![Figure 3.18](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web32x.svg)

Figure 3.18. Block-oriented models combine static nonlinearities (purple) with linear dynamics (blue). The order of the blocks is a structural assumption about the process.

Hammerstein model. The input passes first through the static map, v(k)=f(u(k)), then through the linear dynamics, A(q)y(k)=B(q)q−ndv(k). Written out,

| y(k)=∑i=1naaiy(k−i)+∑j=1nbbjf(u(k−nd−j+1)), | (3.19) |
|---|---|

a NARX model in which the nonlinearity acts only on the inputs. With unit static gain of the linear part, the steady-state characteristic is ys=f(us). The linearization at an operating point multiplies the linear dynamics by the local slope of f: the gain changes with the operating point, the poles do not (example [3.3]). A Hammerstein model describes processes whose speed is the same everywhere and whose sensitivity is not.

Wiener model. The order is reversed: A(q)v(k)=B(q)q−ndu(k), y(k)=f(v(k)). The steady-state characteristic is again ys=f(us), but the nonlinearity now shapes the transients themselves. If f is invertible, v=f−1(y) is a linear function of the inputs, which is why Wiener structures suit pH processes: the titration curve is the output nonlinearity.

Wiener–Hammerstein and Hammerstein–Wiener models. The two mixed structures put the nonlinearity between two linear blocks, as for a nonlinear reaction between a mixing and a measurement dynamics (Wiener–Hammerstein), or a linear block between two nonlinearities, as for a nonlinear actuator and a nonlinear sensor (Hammerstein–Wiener). They are more flexible and harder to identify, because the gain can be distributed between the blocks in infinitely many ways and must be normalized. 

Example 3.9: Telling Hammerstein and Wiener apart

The same static nonlinearity and the same linear dynamics are connected in both orders and excited with steps of different size, and the step responses are normalized by their final values:

```
def hammerstein(u, u0):
    return linear(f(u), f(u0))  # u -> f -> G -> y


def wiener(u, u0):
    return f(linear(u, u0))  # u -> G -> f -> y

```

In the Hammerstein system the static map only changes the size of the input step, so the normalized responses to all steps coincide (fig. [3.19]b). In the Wiener system the shape of the response depends on the size and the direction of the step (panel c). This is a practical test: step tests of different size at the same operating point show which structure fits a process.

!

Figure 3.19. The same static nonlinearity (a) and linear dynamics arranged as a Hammerstein (b) and a Wiener (c) system. The normalized step responses of the Hammerstein system coincide for all step sizes; those of the Wiener system do not.

#### Fuzzy block-oriented models



With a fuzzy model as the static block, the block-oriented structures let knowledge about the steady state (a titration curve, a heat balance) and about the dynamics (a residence time, a time constant) be used separately (fig. [3.20]).

![Figure 3.20](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web33x.svg)

Figure 3.20. Fuzzy block-oriented models. (a) The fuzzy Hammerstein model puts a static fuzzy model before linear dynamics. (b) The hybrid fuzzy convolution model filters the input with a unit-gain impulse response and maps the result through a fuzzy model of the steady state.

Fuzzy Hammerstein model. When the nonlinearity is a static function of the input, as the heating power of an electrical heater, the fuzzy Hammerstein (FH) model [[21](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:fh)] places a static fuzzy model before linear dynamics:

| v(k)=∑l=1Lμl(u(k))dl,y(k)=∑i=1naaiy(k−i)+∑j=1nbbjv(k−nd−j+1). | (3.20) |
|---|---|

With a Ruspini partition of the input and the linear part normalized to unit gain, dl are the steady-state outputs at the peaks of the input terms, and the steady-state characteristic is their piecewise linear interpolation. The FH model is a fuzzy NARX model with the input as scheduling variable and with autoregressive parameters shared by all rules. It has L+na+nb parameters instead of L(na+nb+1), and its local poles do not depend on the operating point, which is right for a process whose nonlinearity is only in the input. Its identification is bilinear in the static and the dynamic parameters (Chapter [7](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1610007)); its control uses the inverse of the static part (Chapter [13](https://complexsystemsintelligence.github.io/fuzzymbc/book/13-control-with-block-oriented-fuzzy.html#x19-24100013)).

Hybrid fuzzy convolution model. Many process units have a strongly nonlinear steady-state behavior and simpler dynamics: the dynamics of a stirred tank follow its residence-time distribution, which depends on the flow but not on the composition. The hybrid fuzzy convolution model (HFCM) of the first edition [[22](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:hfcm)] uses this structure. A gain-independent, normalized impulse response, an FIR model with unit gain, filters the input,

| v(k)=∑j=1Nhj(d)u(k−j),∑jhj=1, | (3.21) |
|---|---|

and a static fuzzy model gives the output, ŷ(k)=fs(v(k),d), where d are measured disturbances (a flow that changes the residence time). Because the impulse response has unit gain, fs is the steady-state characteristic of the process, which can come from steady-state data or a first-principles model, while the shape of hj comes from residence-time knowledge: a first-order stirred tank has hj∝e−jTs∕τ with τ=V∕F; two tanks in series or a heat exchanger hj∝tje−ptj (a gamma-type distribution). The model needs little or no dynamic data.

Two predictors are available. The Wiener-type (parallel) prediction uses ([3.21]) as it stands. The hybrid, series-parallel prediction corrects with the measured output through the inverse of the static map,

| us(k)=fs−1(y(k)),ŷ(k+1)=y(k)+Ks(us)(∑jhju(k+1−j)−us(k)), | (3.22) |
|---|---|

where Ks is the local gain of fs: the model asks which steady input would keep the current output, and predicts the change from the difference between the filtered actual input and that steady input. The hybrid form is the basis of the predictor–corrector controller (Chapter [13](https://complexsystemsintelligence.github.io/fuzzymbc/book/13-control-with-block-oriented-fuzzy.html#x19-24100013)). 

Example 3.10: An HFCM of the pH process without dynamic data (first edition, Example 3.3)

The HFCM of the pH reactor uses nine points of the titration curve as its static map and the residence-time distribution of the reactor as its impulse response:

```
Fs = np.array(
    [515, 517, 517.5, 518, 518.5, 519, 520, 522, 525.0]
)  # knots of the static map
pHs = plant.titration_curve(Fs)  # first-principles steady states
static = TSModel(antecedent=None, n_sets=1, order=0)
from fuzzymbc import Partition, RuleAntecedent  # noqa: E402

static = TSModel(
    antecedent=RuleAntecedent([Partition.ruspini(Fs, name="F")]), order=0
).fit(Fs[:, None], pHs)
irm = FirstOrderIRM(
    tau=lambda d: plant.V / (515.0 + plant.d0[0])
)  # residence time [min]
hfcm = HFCM(static, irm, n_irm=150, dt=plant.dt)

```

No dynamic data are used. The free-run prediction of the HFCM (RMSE 0.05157) is an order of magnitude better than that of the data-driven zero-order model of example [3.7] (0.5319), and its hybrid one-step prediction (0.08185) is better than the one-step prediction of the data-driven model (0.2364) (fig. [3.21]). Knowledge of the steady state and of the residence time is worth more than a large data set here.

!

Figure 3.21. The HFCM, built from the titration curve and the residence-time distribution without dynamic data, follows the process in free run; the data-driven zero-order model drifts.

### 3.12 Multivariable fuzzy models

For several outputs every rule carries a local MIMO ARX model ([3.15]), and all outputs share the antecedents:

| Ri:if z(k)is Aithen y^(k)=∑j=1naAi,jy(k−j)+∑j=1nbBi,ju(k−nd−j+1)+ci. | (3.23) |
|---|---|

Each rule thus holds a complete set of matrices like those of example [3.6], valid in its region: the gains, the interactions and the directionality may differ from region to region. The scheduling variables are chosen where the nonlinearity lives; for a high-purity distillation column these are the two product impurities (table [3.2]), because the gains of the column change by orders of magnitude with the purity. Local estimation decouples into independent weighted least-squares problems, one per output.

### 3.13 Dynamic models in fuzzymbc

All dynamic models of the package share one interface, DynamicModel, so that every controller of Part III accepts every model. FuzzyNARX wraps a static model, usually a TSModel, and feeds it with the regressors; FuzzyHammerstein, HFCM and the linear ARXModel implement the same methods.

fuzzymbc.FuzzyNARX

model: the static model (TSModel, MMFModel or any regressor); na, nb, nk: the orders and the dead time nd; scheduling: names of the regressors in the antecedents ("y(k-1)", "u(k-1)", "y2(k-1)"). Methods (the DynamicModel interface): fit(u, y); predict(u, y), one step ahead (NARX); simulate(u, y_init), free run (NOE); forecast(y_hist, u_hist, u_future), multi-step prediction from the present ([3.7]); local_model(y_hist, u_hist, u_op, H), step response and local ARX model for a controller; local_arx(y_past, u_past, method) and local_arx_at(phi, method); steady_state(us), steady_state_gain(us).

The three configurations of section [3.3] are three methods: predict feeds measured outputs, simulate the model’s own outputs, forecast starts from the measured present and continues with predictions. The local models returned by local_arx are ARXModel objects, so the tools of the linear sections apply to them directly: poles, dcgain, step_response(n) and to_ss().

In a nutshell: Dynamic models

- The regressor φ(k) collects past outputs (na) and past inputs (nb) after the dead time nd.
- The impulse response describes a linear process completely; its sum, the final value of the step response, is the static gain. FIR models truncate it; ARX models describe it with a few past outputs.
- One-step-ahead prediction uses measured outputs (NARX), simulation the model’s own outputs (NOE), multi-step prediction both; models for control are validated in simulation.
- At an operating point the gradient gives the local ARX model, whose poles decide stability, speed and damping, and whose gain is the slope of the steady-state curve. The state-space form stores the past values as the state.
- A dynamic fuzzy model blends local ARX models along the scheduling variables, the variables along which the nonlinearity is described.
- Hammerstein models change the gain but not the poles with the operating point; Wiener models put the nonlinearity after the dynamics; fuzzy versions separate steady-state and dynamic knowledge.

### Questions

1.
Write the regressor of a model with na=2, nb=2, nd=3. Which is the most recent input it contains?

2.
The impulse response of a process is h=0.1,0.3,0.2,0.1,0.05,0. What is its static gain? Sketch its step response.

3.
A first-order model has a=0.95 at Ts=10 s. What is its time constant? Its 95 % settling time?

4.
Why is a model with a good one-step-ahead fit not necessarily a good model for predictive control?

5.
Write the state-space form of a first-order model y(k)=ay(k−1)+b1u(k−1)+b2u(k−2).

6.
In example [3.6], compute the steady-state change of both compositions when the reflux and the boilup are both increased by 0.1. Why is it so small?

7.
A tank has a level-dependent outflow and a constant-speed inflow pump. Which scheduling variable would you choose, and what would the rules say?

8.
Give a physical reason why a pH process is better described by a Wiener than by a Hammerstein model.
