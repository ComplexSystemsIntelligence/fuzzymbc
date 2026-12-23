# 11 Model predictive control with fuzzy models

> Model predictive control (MPC) is the most widely used advanced control method in the process industries.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html

## Chapter 11
Model predictive control with fuzzy models

Model predictive control (MPC) is the most widely used advanced control method in the process industries. Its idea is simple: at every sample, use a model to predict the output over a future horizon, choose the future input moves that keep the prediction close to the reference without moving the inputs too much and without violating the limits of the process, apply the first move, and repeat at the next sample with the new measurement. MPC is a framework rather than one algorithm, and the chapter first separates the framework from its two classical algorithms, dynamic matrix control (DMC) and generalized predictive control (GPC). It then develops the framework step by step: the receding-horizon principle, the prediction equations of a linear model (free and forced response, the dynamic matrix), the cost function and the meaning of its tuning parameters (prediction horizon, control horizon, move suppression), constraints and the resulting quadratic program, and offset-free control. It then extends MPC to fuzzy models, first by instantaneous linearization at every sample, then as full nonlinear MPC, and shows how the controllers are organized in fuzzymbc.

### 11.1 The receding-horizon principle

An inverse-model controller (Chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010)) looks one step ahead. A predictive controller looks further: it considers the whole future response of the process to a sequence of input moves and chooses the sequence that is best over a horizon (fig. [11.1]).

![Figure 11.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web63x.svg)

Figure 11.1. The receding-horizon principle. At timekthe controller predicts the output for a sequence ofHcfuture input moves (held constant afterwards) and chooses the moves that bring the prediction close to the reference trajectory over the prediction horizon. Only the first move is applied; atk+1the computation is repeated with the new measurement.

Three features distinguish MPC from the controllers of the previous chapter:

- It anticipates. The controller sees the predicted consequences of its moves over a horizon; future reference changes and dead times are handled naturally.
- It optimizes. The moves are the solution of an optimization problem, so conflicting goals (accuracy against input effort, several outputs against each other) are traded off explicitly.
- It respects constraints. Limits on inputs, input moves and outputs are part of the optimization problem, not an afterthought.

Repeating the optimization at every sample with a new measurement makes MPC a feedback controller: model errors and disturbances are corrected because every prediction starts from the measured present.

Figure [11.2] shows this on the Hammerstein system of the book. The controller has been frozen at one sample shortly after a set-point change; the figure shows what it “sees”: the measured past, the reference over the horizon, the free response (what would happen if the input stayed where it is), the optimal predicted output and the planned input sequence.

![Figure 11.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/figures/10_predictive_control/plot_00_receding_horizon_1.png)

Figure 11.2. A predictive controller frozen at one sample. Top: the measured output, the reference, the free response if the input were held, and the optimal prediction over the horizonHp=12. Bottom: the past inputs and the planned moves (Hc=3), the input limits dashed. Only the first planned move is applied.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/fuzzymbc/blob/gh-pages/notebooks/auto_examples/10_predictive_control/plot_00_receding_horizon.ipynb)[Example `plot_00_receding_horizon.py` in the gallery](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_00_receding_horizon.html)

### 11.2 The elements of a predictive controller

Every MPC algorithm consists of the same elements (fig. [11.3]): a prediction model, a reference trajectory, a cost function, constraints, an optimizer, and the receding-horizon implementation with feedback of the measurement. The algorithms in the literature (DMC, GPC, MPC with state-space models, nonlinear MPC) differ in the kind of model and in how the optimization is solved, not in this structure [[47](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@camacho:2007)].

![Figure 11.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web64x.svg)

Figure 11.3. The elements of a predictive controller. At every sample the prediction model computes from the measured past the free responsepand the effectΘof future moves; the optimizer chooses the moves under the constraints; the first move is applied.

### 11.3 The framework and the classical algorithms: DMC and GPC

The words MPC and GPC are often used interchangeably, but they mean different things. Model predictive control is the framework of fig. [11.3]: any model, any cost, any constraints, solved over a receding horizon. A specific algorithm fixes the model type, how the free response is computed, which disturbance is assumed and how the cost is defined. Two algorithms shaped the field, and both live on in the fuzzy predictive controllers of this book.

Dynamic matrix control. DMC was developed at Shell in the 1970s [[48](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@cutler:1980)]. The model is the step response of the process, measured in plant tests, S1,…,SN, truncated when it has settled. The free response is computed from the stored past moves, and the difference between the measured output and the model output is assumed to be a constant output disturbance that continues unchanged over the horizon. The cost penalizes the predicted control errors and the moves, and the moves are found by least squares, later by a QP. DMC needs no parametric model and handles any stable process, but the step-response model must be long and it cannot describe unstable processes.

Generalized predictive control. GPC was introduced by Clarke, Mohtadi and Tuffs [[49](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@clarke:1987)] in the language of adaptive control. Its model is a transfer function with a noise model, the CARIMA (controlled autoregressive integrated moving average) model

| A(q−1)y(k)=B(q−1)u(k−1)+C(q−1)e(k)Δ,Δ=1−q−1, | (11.1) |
|---|---|

where e is white noise. The integrated noise e∕Δ models disturbances that drift and steps that persist, the typical disturbances of process plants, and it is the source of the integral action of GPC. With C=1 and A~=ΔA, the optimal j-step-ahead prediction is obtained by separating the future noise, which cannot be predicted, from the known past. This is done by the Diophantine equation

| 1=Ej(q−1)A~(q−1)+q−jFj(q−1), | (11.2) |
|---|---|

in which Ej has degree j−1 and Fj the degree of A~ minus one. Multiplying ([11.1]) by EjΔqj and using ([11.2]) gives

| ŷ(k+j\|k)=Gj(q−1)Δu(k+j−1)⏟future and past moves+Fj(q−1)y(k)⏟measured outputs,Gj=EjB. | (11.3) |
|---|---|

The first j coefficients of Gj are the step-response coefficients of the model, so the part of ([11.3]) that contains future moves is exactly the forced response ([11.5]) with the dynamic matrix Θ; everything else forms the free response. The polynomials Ej and Fj follow recursively from E1=1, F1=q(1−A~): with fj,0 the leading coefficient of Fj,

| Ej+1=Ej+fj,0q−j,Fj+1=q(Fj−fj,0A~). | (11.4) |
|---|---|

The GPC cost is ([11.7]) below, with the prediction horizons Hp1, Hp, the control horizon Hc and the move suppression λ, all introduced by Clarke et al.

The relation of the two. DMC and GPC compute the same forced response; they differ in the free response, that is, in the assumed disturbance. DMC assumes a constant offset at the output; GPC with the CARIMA model assumes an integrated disturbance that enters the model equation and is filtered by the process dynamics 1∕A. For a step disturbance at the input of the process the GPC assumption is the right one and gives faster rejection; for measurement offsets the DMC assumption is. fuzzymbc offers both as disturbance="output" and "equation" (Section [11.7]). The fuzzy predictive controllers of this book are GPC-type controllers whose linear model changes with the operating point: the fuzzy model supplies Θ and the free response at every sample. 

Example 11.1: The GPC predictor from the Diophantine equation

For the first-order process y(k)=0.8y(k−1)+0.4u(k−1) the Diophantine equation is solved recursively by ([11.4]) for Hp=10, and the GPC gain is computed for Hc=2, λ=0.1:

```
At = np.array([1.0, -(1 + a), a])  # A~ = (1 - q^-1)(1 - a q^-1)
E, F = [np.array([1.0])], [-At[1:]]  # j = 1: E_1 = 1, F_1 = q (1 - A~)
for j in range(1, Hp):
    f0 = F[-1][0]
    E.append(np.r_[E[-1], f0])  # E_{j+1} = E_j + f_{j,0} q^-j
    F.append(np.r_[F[-1][1:], 0.0] - f0 * At[1:])  # F_{j+1}
# G_j = E_j B with B = b: its coefficients are the step response
S = b * E[-1]
S_model = b * (1 - a ** np.arange(1, Hp + 1)) / (1 - a)
print("coefficients of G_j:   ", np.round(S[:5], 4))
print("step response of model:", np.round(S_model[:5], 4))
# dynamic matrix and the gain of the unconstrained GPC (first row)
Theta = np.array(
    [[S[j - i] if j >= i else 0.0 for i in range(Hc)] for j in range(Hp)]
)
K = np.linalg.solve(Theta.T @ Theta + lam * np.eye(Hc), Theta.T)[0]

```

The coefficients of Gj coincide with the step response of the model (largest difference 8.882×10−16, fig. [11.4]a): the predictor of GPC contains the dynamic matrix. With B of degree zero, the free response is Fjy(k) alone, and the control loop is short:

```
n = 80
r = np.ones(n)
d = np.where(np.arange(n) >= 40, -0.5, 0.0)  # load step at the input
y, u = np.zeros(n + 1), np.zeros(n)
for k in range(1, n):
    # free response p_j = F_j y(k): the predictor with no further moves
    p = np.array([Fj[0] * y[k] + Fj[1] * y[k - 1] for Fj in F])
    u[k] = u[k - 1] + K @ (r[k] - p)
    y[k + 1] = a * y[k] + b * (u[k] + d[k])
print(f"output before the load step {y[39]:.4f}, at the end {y[n]:.4f}")

```

A load step of −0.5 at the process input at k=40 is rejected without offset (fig. [11.4]b): the output returns to 1.0000, because the integrated noise model expects exactly this kind of disturbance. The same controller is LinearMPC with the equation-error disturbance model:

```
arx = ARXModel(A=np.array([[[a]]]), B=np.array([[[b]]]), c=np.zeros(1))
mpc = LinearMPC(arx, hp2=Hp, hc=Hc, lam=lam, disturbance="equation")
mpc.reset(np.zeros(1), np.zeros(1))
y2, u2 = np.zeros(n + 1), np.zeros(n)
for k in range(1, n):
    u2[k] = mpc.step(np.ones((mpc.preview, 1)), y2[k : k + 1])[0]
    y2[k + 1] = a * y2[k] + b * (u2[k] + d[k])
print("largest difference of the inputs:", np.abs(u2 - u).max())

```

Its inputs agree with those of the hand-written GPC to 4.885×10−15.

!

Figure 11.4. The GPC predictor. (a) The coefficients ofGj=EjBare the step response of the model. (b) The unconstrained GPC follows a set point and rejects a load step without offset.

### 11.4 Prediction with a linear model

#### 11.4.1 Free and forced response

Consider first a linear model with step-response coefficients S1,S2,… (Sj is the output j samples after a unit input step; Sj=0 for j≤0). Write the future inputs as the input held at its last value plus moves: u(k+l)=u(k−1)+∑ ⁡m=0lΔu(k+m), with Δu(k+l)=0 for l≥Hc, so the input is held after the control horizon. By superposition, the predicted output is the sum of two parts:

| ŷ(k+j)=p(k+j)⏟free response+∑l=0Hc−1Sj−lΔu(k+l)⏟forced response,j=1,…⁡,Hp. | (11.5) |
|---|---|

The free response p(k+j) is what the output would do if no further move were made: the consequence of the past inputs, the current state and the current disturbance estimate. The forced response is the effect of the future moves; each move Δu(k+l) acts like a step that starts l samples later (fig. [11.5]).

![Figure 11.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web65x.svg)

Figure 11.5. Superposition of the free and the forced response. Each future move adds a step response, shifted to the sample where the move is made and scaled by its size; the predicted output is the sum of the free response and these contributions (shown schematically for two moves).

#### 11.4.2 The dynamic matrix

Collecting the predictions from j=Hp1 to Hp and the moves into vectors, Y^=[ŷ(k+Hp1),…,ŷ(k+Hp)]T and ΔU=[Δu(k),…,Δu(k+Hc−1)]T, gives

| Y^=p+ΘΔU,Θ=[SHp1SHp1−1⋯SHp1−Hc+1⋮⋮]. | (11.6) |
|---|---|

Θ is the dynamic matrix; its column l is the step response delayed by l samples. For Hp1=1, Hp=3, Hc=2 it is

| Θ=[S10S2S1]. |
|---|

The minimum prediction horizon Hp1 is chosen larger than one when the process has a dead time nd: the outputs before k+nd cannot be influenced and need not be penalized. For MIMO processes the Sj are q×m matrices and Θ is a block matrix (dynamic_matrix).

### 11.5 The cost function and the tuning parameters

The cost of the generalized predictive controller [[49](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@clarke:1987)], used by all predictive controllers of the book, is

| J=∑j=Hp1Hp(w(k+j)−ŷ(k+j))2+λ∑j=0Hc−1Δu(k+j)2=‖w−p−ΘΔU‖2+λ‖ΔU‖2. | (11.7) |
|---|---|

The first term penalizes the deviation of the prediction from the reference trajectory, the second the input moves. For several outputs and inputs the squares become weighted norms with weight matrices Q and Λ. Without constraints, setting the gradient to zero gives the explicit solution

| ΔU∗=(ΘTΘ+λI)−1ΘT(w−p),u(k)=u(k−1)+Δu∗(k). | (11.8) |
|---|---|

Only the first element is applied. Since p depends linearly on past inputs and outputs, the unconstrained GPC with a linear model is a linear controller with integral action; its gain is fixed by the tuning parameters (table [11.1]).

Table 11.1. The tuning parameters of a predictive controller.

| parameter | meaning | typical choice |
|---|---|---|
| minimum horizonHp1 | first predicted sample in the cost | dead timend |
| prediction horizonHp | how far the controller looks ahead | about the settling time of the process |
| control horizonHc | number of free future moves | 1–3; more only for difficult dynamics |
| move suppressionλ | penalty on input moves | increased until the input is smooth enough |
| reference filterα | speed of the reference trajectory | desired closed-loop speed |
| weightsQ | relative importance of outputs (MIMO) | scaled to comparable ranges |

The effect of the parameters. A short prediction horizon makes the controller aggressive: it tries to correct the next few samples at any price, which can make the input chatter on processes with slow or inverse-response dynamics. A long horizon makes it consider the slow part of the response, which usually calms it; with reference preview it also starts moving earlier before a known set-point change. A control horizon of one move means the controller plans a single step of the input, a robust and cautious choice; more moves allow faster responses. Move suppression trades speed against input effort directly. Figure [11.6] shows these effects on the Hammerstein system, with the integral squared error (ISE) of the output and the total variation (TV, the sum of the absolute input moves) as measures. Here Hp=3 and Hp=8 give practically the same response (ISE 1.835 and 1.876): the process settles within a few samples. Hp=20 starts moving the input long before the set-point change, and since the linearization made at the current operating point is not accurate that far ahead, the response overshoots (ISE 3.540, TV 5.608). A single move (Hc=1) is slow (ISE 5.571); five moves are hardly better than two (1.853 against 1.981). The move suppression has the clearest effect: λ=0.05 lets the input chatter (TV 9.813 against 2.536 for λ=0.5), while λ=5 gives a smooth but slower response (TV 1.303, ISE 3.132).

![Figure 11.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/figures/10_predictive_control/plot_00_receding_horizon_2.png)

Figure 11.6. The effect of the tuning parameters of a fuzzy predictive controller on the Hammerstein system: (a) prediction horizon, (b) control horizon, (c) move suppression; output (top) and input (bottom). The base setting isHp=10,Hc=2,λ=0.5.

### 11.6 Constraints and the quadratic program

The inputs of a process are limited (a valve between closed and open), their rate of change is limited (actuator speed, mechanical stress), and outputs may have to stay within safety or quality limits. With L the lower triangular matrix of ones, the future inputs are U=u(k−1)1+LΔU, and all such limits are linear in ΔU:

| umin⁡1≤u(k−1)1+LΔU≤umax⁡1,\|ΔU\|≤Δumax⁡1,ymin⁡1≤p+ΘΔU≤ymax⁡1. | (11.9) |
|---|---|

Minimizing ([11.7]) subject to ([11.9]) is a convex quadratic program,

| min⁡ΔUΔUT(ΘTQΘ+Λ)ΔU+2(p−w)TQΘΔUsubject to (11.9), | (11.10) |
|---|---|

which fuzzymbc solves with OSQP [[24](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@stellato:2020)] at every sample. Note that clipping the solution of the unconstrained problem ([11.8]) to the limits is not the same as solving the QP: the QP redistributes the effort among the moves when one of them hits a limit.

When is the QP feasible? The input constraints alone are feasible under three conditions: the bounds do not change with time, the previous input u(k−1) lies within them, and a zero move is admissible (Δumax ⁡≥0). Then ΔU=0, holding the input, satisfies all of them. If one condition fails, the set can be empty. A previous input outside the bounds is the typical case: after a manual intervention or a change of the bounds, u(k−1)=2 with 0≤u≤1 and |Δu|≤0.1 leaves no admissible move, since the first move must bring the input down by at least one. Output constraints may be infeasible even when the input constraints are not, for instance after a large disturbance, because no admissible input keeps the predicted output within its limits. A QP solver returns a status in these cases, and its iterate is then meaningless: without checking the status, OSQP returned the move 2.1×109 for the example above. fuzzymbc therefore never applies the iterate of an unsuccessful solve. If the output constraints make the problem infeasible, they are dropped for this sample and the status says so; industrial MPC uses soft constraints with slack variables for the same purpose [[50](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@rawlings:2017)]. If the input constraints themselves are infeasible, the controller applies the safest admissible move: it holds the input where the rate limit allows it and otherwise moves it to the nearest bound, because physical limits take priority over rate limits. The status "infeasible: safe move" is recorded in info["status"]. The same rule holds for every QP of the package: a constrained estimate, a projection or an MMF fit that the solver cannot certify raises QPError instead of returning a number.

### 11.7 Offset-free predictive control

A prediction that starts from the measured present but uses an imperfect model will be biased, and the controller would leave a steady-state offset. The remedy is the same as in IMC: estimate the model error and add it to the prediction. With the filtered one-step prediction error

| ef(k)=γef(k−1)+(1−γ)(y(k)−ŷ(k\|k−1)), | (11.11) |
|---|---|

two assumptions on how the error continues are available in fuzzymbc (disturbance=):

- "output": the error is a constant offset of the output, ŷ(k+j)←ŷ(k+j)+ef(k); this is the classical DMC and IMC choice, robust and simple.
- "equation": the error is a constant error of the model equation, which propagates through the autoregressive dynamics of the local model; the correction grows over the horizon. This is the CARIMA assumption of GPC (example [11.1]). It removes the offset when the model is used one step ahead, as with fuzzy Hammerstein models (Chapter [13](https://complexsystemsintelligence.github.io/fuzzymbc/book/13-control-with-block-oriented-fuzzy.html#x19-24100013)); the error should then be filtered, because the propagation amplifies its fluctuations.

### 11.8 Predictive control with fuzzy models

With a nonlinear model, the prediction is no longer a linear function of the moves, and ([11.6]) does not hold. The fuzzy model offers a way out that keeps the QP: instantaneous linearization [[51](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2001:instlin)]. At every sample (fig. [11.7]):

1.
the free response p is computed with the nonlinear fuzzy model, by simulating it from the present with the input held (it is exact as far as the model is);

2.
a local linear model is extracted from the fuzzy model at the current operating point (Section [3.10](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-890003.10)); its step response gives the dynamic matrix Θ of the forced response;

3.
the QP ([11.10]) is solved and the first move applied.

The linearization is repeated at every sample, so the controller adapts its gain to the operating point, like a gain-scheduled controller, but with all the advantages of MPC.

![Figure 11.7](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web66x.svg)

Figure 11.7. Predictive control with instantaneous linearization of a fuzzy model. The free response comes from the nonlinear model, the forced response from a local linear model extracted at the current operating point; the optimization remains a quadratic program.

Four design decisions. A fuzzy-model-based GPC is defined by four choices [[1](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2003)]:

Identification

of the model: local or global estimation (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)).

Linearization

for the forced response: LPV interpretation of the rules or Taylor expansion (Section [2.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-570002.9)).

Free response

from the nonlinear model or from the extracted linear model.

Model error compensation

with the filtered one-step model error, or none.

The rule of Section [2.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-570002.9) predicts which combinations work: a globally identified model must not be read with the LPV interpretation; a locally identified one works with both linearizations. Example [11.2] compares all sixteen combinations. fuzzymbc exposes the choices as arguments of FuzzyMPC.

### 11.9 Nonlinear MPC

When the operating point moves a lot within the horizon, one linearization per sample is not enough: the linear model extracted at the present does not describe the response far ahead. Nonlinear MPC optimizes the moves on the fuzzy model’s own multi-step prediction Y^(ΔU). fuzzymbc solves this problem by sequential quadratic programming of the Gauss–Newton type (algorithm [11.1]): each iteration linearizes the prediction around the current move sequence, by finite differences of the model’s forecast, solves the QP of the linearized problem, and accepts the step after a backtracking line search. The line search puts feasibility first: a step is accepted if it reduces the violation of the output constraints on the nonlinear prediction, or, at equal violation, if it reduces the true cost. A search on the cost alone can get stuck at an infeasible plan: for y(k+1)=u(k) with the reference 0 and the constraint y≥1, the optimum is u=1, but from u=0 every feasible step increases the tracking cost. The final plan is checked again on the nonlinear prediction, and a remaining violation is reported. The previous solution, shifted by one sample, warm-starts the next sample. The method converges to a local optimum of the nonlinear problem and reduces to instantaneous linearization when it stops after one iteration. Efficient optimization for fuzzy MPC was analyzed by Mollov et al. [[52](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@mollov:2004)]; large problems can use dedicated NMPC tools such as do-mpc [[53](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@fiedler:2023)].

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web67x.svg)

### 11.10 Predictive controllers in fuzzymbc

All predictive controllers of the package share one structure, which follows the elements of fig. [11.3]:

- the prediction model is any DynamicModel: its method forecast gives the free response, and its method local_model gives the local linear model whose step response fills the dynamic matrix (without it, the forecast is differentiated numerically);
- the cost and constraints are arguments of the constructor: the horizons hp1, hp2 and hc, the weights Q and lam, and the limits u_min, u_max, du_max, y_min and y_max;
- the optimizer is the QP of solve_gpc_qp, or the SQP loop when the option strategy is set to "nmpc";
- the receding horizon is step(r, y), called once per sample by simulate_closed_loop or by a real-time loop; with record=True the controller keeps its predictions and plans for analysis (fig. [11.2]).

LinearMPC is the same controller with a fixed ARX model, DMC the classical dynamic matrix control with a step-response model, and FuzzyHammersteinMPC (Chapter [13](https://complexsystemsintelligence.github.io/fuzzymbc/book/13-control-with-block-oriented-fuzzy.html#x19-24100013)) and AdaptiveFuzzyMPC (Chapter [14](https://complexsystemsintelligence.github.io/fuzzymbc/book/14-adaptive-grey-box-predictive-control.html#x20-25200014)) specialize the prediction model.

```
horizons = dict(hp1=1, hp2=12, hc=3, lam=0.5)
limits = dict(u_min=1.0, u_max=2.0, du_max=0.25)
mpc = FuzzyMPC(
    model,
    **horizons,
    **limits,
    linearization="taylor",
    free_response="nonlinear",
    record=True,
)
res = simulate_closed_loop(HammersteinSystem(), mpc, r, u0=[1.5])
# what the controller planned at k = 22
snap = mpc.info["predictions"][22]

```

In a nutshell: Model predictive control

- Predict over a horizon, optimize the moves, apply the first, repeat: feedback through the receding horizon.
- Linear prediction = free response + dynamic matrix × moves; the cost with constraints is a QP.
- Tuning: Hp1 from the dead time, Hp about the settling time, small Hc, λ for smooth inputs.
- Fuzzy models: free response from the nonlinear model, forced response from the local linear model at every sample; global models need the Taylor linearization; nonlinear MPC by SQP when the operating point moves far within the horizon.



Example 11.2: Sixteen configurations on a Hammerstein system (first edition, Example 5.3)

Table [11.2] lists the MSE of the control error for all combinations of the four design decisions on the Hammerstein system of example [3.8](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-91018r8) (fig. [A.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-276001r5)) (Hp1=1, Hp=5, Hc=1, λ=0). The globally identified model with the LPV interpretation is the only clearly worse case; with Taylor linearization the same model is as good as the locally identified ones. Nonlinear MPC on the global model reaches MSE 0.06461 (fig. [11.8]).

Table 11.2. The sixteen configurations of the fuzzy predictive controller for the Hammerstein system (Example 5.3): mean squared tracking error. The best value is set in bold; the last row is the full nonlinear MPC.

| identification | linearization | free response | model-error comp. | MSE |
|---|---|---|---|---|
| global | LPV | linear | no | 0.0862 |
| global | LPV | linear | yes | 0.0862 |
| global | LPV | nonlinear | no | 0.0862 |
| global | LPV | nonlinear | yes | 0.0862 |
| global | taylor | linear | no | 0.0666 |
| global | taylor | linear | yes | 0.0666 |
| global | taylor | nonlinear | no | 0.0666 |
| global | taylor | nonlinear | yes | 0.0666 |
| local | LPV | linear | no | 0.0663 |
| local | LPV | linear | yes | 0.0658 |
| local | LPV | nonlinear | no | 0.0663 |
| local | LPV | nonlinear | yes | 0.0658 |
| local | taylor | linear | no | 0.0666 |
| local | taylor | linear | yes | 0.0661 |
| local | taylor | nonlinear | no | 0.0666 |
| local | taylor | nonlinear | yes | 0.0661 |

nonlinear MPC (Gauss–Newton SQP)

|  | 0.0646 |

```
settings = dict(hp1=1, hp2=5, hc=1, lam=0.0, u_min=1.0, u_max=2.0)
choices = itertools.product(
    ("local", "global"),
    ("lpv", "taylor"),
    ("nonlinear", "linear"),
    (False, True),
)
rows, runs = , {}
for est, lin, free, imc in choices:
    ctrl = FuzzyMPC(
        models[est],
        linearization=lin,
        free_response=free,
        imc=imc,
        **settings,
    )
    label = f"{est}/{lin}/{free}/{’IMC’ if imc else ’-’}"
    res = simulate_closed_loop(HammersteinSystem(), ctrl, r, label=label)
    rows.append(
        dict(
            identification=est,
            linearization=lin,
            free_response=free,
            IMC=imc,
            MSE=float(res.mse[0]),
        )
    )
    runs[label] = res
nmpc = FuzzyMPC(models["global"], strategy="nmpc", **settings)
res_nmpc = simulate_closed_loop(
    HammersteinSystem(), nmpc, r, label="global model, nonlinear MPC"
)
table = pd.DataFrame(rows)
print(table.to_string(index=False))
print(f"nonlinear MPC (global model): MSE = {res_nmpc.mse[0]:.4f}")

```

!

Figure 11.8. The globally identified Hammerstein model in the GPC: Taylor linearization tracks the references, the LPV interpretation of its rules gives wrong local gains, so the control signal chatters between its bounds and the output does not settle at the set point.



Example 11.3: pH control (first edition, Example 5.4)

The 24-rule zero-order model of example [3.7](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-91001r7), a first-order model on the same grid, and nonlinear MPC with the first-order model control the pH process (Hp1=1, Hp=3, Hc=1). The benchmark is a PI controller whose gain and integral time were optimized for the IAE of this very task. Table [11.3] summarizes the results. The PI controller, tuned on the task, has the smallest IAE; the predictive controllers with the first-order model have much smaller ISE, i.e. smaller large deviations, and the zero-order model, coarse around the equivalence point, leaves small persistent deviations that its IAE reveals. Zero-order rules have no local linear models, so only their Taylor linearization can be used (fig. [11.9]).

Table 11.3. pH control (Example 5.4): integral absolute and squared errors over 480 min (sample sums multiplied byTs).

| Controller | IAE | ISE |
|---|---|---|
| PI, optimized for this task | 3.543 | 4.000 |
| MPC, zero-order model (24 rules) | 25.96 | 3.248 |
| MPC, first-order model (24 rules) | 5.463 | 1.308 |
| NMPC, first-order model | 5.308 | 1.019 |

```
settings = dict(
    hp1=1, hp2=3, hc=1, lam=0.0, imc=True, u_min=514.0, u_max=525.0
)
taylor = dict(linearization="taylor", free_response="nonlinear")
controllers = {
    "MPC, zero-order model": FuzzyMPC(model, **taylor, **settings),
    "MPC, first-order model": FuzzyMPC(model1, **taylor, **settings),
    "NMPC, first-order model": FuzzyMPC(model1, strategy="nmpc", **settings),
}
runs = {}
for name, ctrl in controllers.items():
    plant = PHProcess(u_min=512.0, u_max=525.0)
    runs[name] = simulate_closed_loop(plant, ctrl, r, x0=x0, label=name)
res_mpc, res_mpc1, res_nmpc = runs.values()

```

!

Figure 11.9. pH control with an optimized PI controller, the GPC with the zero-order fuzzy model and nonlinear MPC with a first-order fuzzy model.

Camacho and Bordons [[47](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@camacho:2007)] and Rawlings, Mayne and Diehl [[50](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@rawlings:2017)] are textbooks on MPC. Fuzzy predictive control by instantaneous linearization is developed in [[51](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2001:instlin)], its optimization in [[52](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@mollov:2004)].

### Questions

1.
Solve the Diophantine equation ([11.2]) for j=1,2 and A=1−0.5q−1 by hand, and check the result with the recursion ([11.4]).

2.
Write the dynamic matrix for Hp1=2, Hp=4, Hc=2.

3.
Why is the unconstrained GPC with a linear model a linear controller? Where does its integral action come from?

4.
Why is clipping the unconstrained solution to the input limits worse than solving the QP?

5.
In fig. [11.6], why does the long prediction horizon start moving the input before the set-point change, and why does it overshoot with instantaneous linearization?

6.
Which of the sixteen configurations of example [11.2] would you choose for a model estimated by gradient training (Chapter [9](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1860009))?
