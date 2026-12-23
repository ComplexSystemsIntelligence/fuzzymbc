# 12 Multivariable fuzzy predictive control

> The predictive controller of Chapter 11 extends to several inputs and outputs without change of principle: the local model is a MIMO ARX model, the step-response coefficients are matrices, and one QP optimizes all inputs…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/12-multivariable-fuzzy-predictive-control.html

## Chapter 12
Multivariable fuzzy predictive control

The predictive controller of Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011) extends to several inputs and outputs without change of principle: the local model is a MIMO ARX model, the step-response coefficients are matrices, and one QP optimizes all inputs together. This chapter first explains why multivariable processes need such a controller, by showing how single-loop controllers fail on an interacting, ill-conditioned process. It then writes out the multivariable predictive controller with local linear models of a MIMO fuzzy model, and applies it to the distillation column with the model of Chapter [8](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-1740008), comparing it with the same controller built on a single linear model.

### 12.1 Why multivariable control

Interaction. The distillation column of Chapter [8](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-1740008) has two inputs, reflux and boilup, and two outputs, the top and bottom impurities, and every input moves both outputs. The simplest controller pairs them, reflux with the top and boilup with the bottom, and closes two single loops with PI controllers. Each controller then sees, besides its own input, the moves of the other controller as a disturbance: when the top controller increases the reflux to purify the distillate, more light component reaches the bottom, the bottom controller increases the boilup, which sends more heavy component to the top, and the top controller has to act again. The two controllers fight each other, and with strong interaction the loops must be detuned to remain stable.

Directionality. The column is also ill-conditioned (Section [8.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-1750008.1)): the gain in the low-gain direction, moving both inputs together, is between seventy and several hundred times smaller than in the high-gain direction, depending on the operating point (example [8.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-184001r1)). To make both products purer at the same time, a controller must move the inputs in the low-gain direction by large amounts while keeping their difference almost constant; single-loop controllers, each looking at one output, cannot coordinate such moves. A multivariable controller with a model of the interaction moves both inputs together, in the right proportion. With a fuzzy model, the interaction model, and with it the directionality, changes with the operating point, which matters for a column whose gains change by orders of magnitude with the purity (example [8.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-184001r1)).

The loop. The multivariable fuzzy predictive controller (fig. [12.1]) receives the reference trajectories of both outputs and the measurements of both impurities; at every sample it extracts the local MIMO model of the fuzzy model at the current operating point, computes the free response of both outputs with the nonlinear model, and solves one QP for the moves of both inputs.

![Figure 12.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web68x.svg)

Figure 12.1. Multivariable fuzzy predictive control of the distillation column. The MIMO fuzzy model supplies the free response and the block dynamic matrix of the local model at the measured impurities; one QP computes the moves of reflux and boilup together.

### 12.2 MIMO GPC with local linear models

For m inputs and q outputs the elements of Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011) keep their meaning; only their sizes change (fig. [12.2]). The step-response coefficients become q×m matrices whose entry (o,l) is the response of output o to a unit step of input l; the dynamic matrix collects them in blocks; the move vector stacks the moves of all inputs, and one QP chooses all of them together. The off-diagonal blocks are the model of the interaction: it is through them that the controller knows that moving the reflux also changes the bottom purity.

![Figure 12.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web69x.svg)

Figure 12.2. The block dynamic matrix of a predictive controller with two inputs and two outputs (Hp1=1,Hp=4,Hc=2). The off-diagonal entries of every block describe the interaction.

The cost of the multivariable controller weights the outputs and the moves separately,

| J=∑j=Hp1Hp(w(k+j)−y^(k+j))TQ(w(k+j)−y^(k+j))+∑j=0Hc−1Δu(k+j)TΛΔu(k+j), | (12.1) |
|---|---|

so that the output weights Q set the relative importance of the products and the move suppression Λ=diag(λ1,λ2) the willingness to move each input. Because the impurities are small numbers, of the order of 10−3, the move suppression must be small too; its scale is set by the ratio of the squared output errors to the squared moves.

At sample k the local MIMO ARX model at the current regressor is extracted from the TS model (LPV interpretation of the locally identified rules). Its state-space realization (Section [3.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-800003.5)) gives the q×m step-response matrices Sj, which form the block dynamic matrix Θ of ([11.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-222001r6)); the free response is the nonlinear multi-step prediction of the fuzzy model. The output weights Q and the move suppression Λ=diag(λ1,λ2) balance the two loops; bounds on the inputs and on their moves enter the QP. Nothing in FuzzyMPC is specific to one input or output.

In fuzzymbc.FuzzyMPC with a multi-output FuzzyNARX model; the weights Q and lam and the limits u_min, u_max and du_max take one value per output or input. 

Example 12.1: Multivariable MPC of the distillation column (first edition, Example 5.5)

The controller uses the horizons of the first edition, Hp1=2, Hp=8, Hc=2. With the move suppression Λ=diag(0.002,0.003) it follows the reference sequence of the first edition with RMSE 7.34×10−4 and 4.61×10−4 on the top and bottom impurities; the same controller with a linear model reaches 7.91×10−4 and 5.3×10−4; the ten times larger move suppression of the first edition gives a slower response (1.528×10−3 and 1.159×10−3). Table [12.1] lists all experiments. On random set points over a wider range of impurities the fuzzy controller keeps its advantage (1.043×10−3, 8.16×10−4 against 1.132×10−3, 9.92×10−4, fig. [12.4]). Under unmeasured feed disturbances of ±10%, which the identification experiment did not contain, the linear controller is slightly better: a fuzzy model is only as good as the operating conditions it has seen.

Table 12.1. Multivariable MPC of the distillation column: RMSE of the top (y1) and bottom (y2) impurities.

| Experiment | y1 | y2 |
|---|---|---|
| fuzzy MPC, reference of the first edition | 7.34×10−4 | 4.61×10−4 |
| linear MPC, same reference | 7.91×10−4 | 5.3×10−4 |
| fuzzy MPC, move suppression of the first edition | 1.528×10−3 | 1.159×10−3 |
| fuzzy MPC, feed disturbances | 1.456×10−3 | 1.571×10−3 |
| linear MPC, feed disturbances | 1.189×10−3 | 1.425×10−3 |
| fuzzy MPC, wide range of set points | 1.043×10−3 | 8.16×10−4 |
| linear MPC, wide range of set points | 1.132×10−3 | 9.92×10−4 |

```
def controller(mdl, lam=(0.002, 0.003)):
    return FuzzyMPC(
        mdl,
        hp1=2,
        hp2=8,
        hc=2,
        Q=1.0,
        lam=lam,
        linearization="lpv",
        imc=True,
        u_min=[0.5, 0.5],
        u_max=[6.0, 6.0],
        du_max=[0.5, 0.5],
    )


unmeasured = dict(disturbance=dist, measured_disturbance=False)
lam0 = (0.002, 0.003)
cases = {  # name: model, move suppression, reference, disturbances
    "fuzzy MPC": (fuzzy, lam0, r, {}),
    "linear MPC": (linear, lam0, r, {}),
    "fuzzy MPC, book weights": (fuzzy, (0.02, 0.03), r, {}),
    "fuzzy MPC, disturbances": (fuzzy, lam0, r, unmeasured),
    "linear MPC, disturbances": (linear, lam0, r, unmeasured),
    "fuzzy MPC, wide range": (fuzzy, lam0, r_wide, {}),
    "linear MPC, wide range": (linear, lam0, r_wide, {}),
}
runs = {}
for name, (mdl, lam, ref, kw) in cases.items():
    ctrl = controller(mdl, lam)
    runs[name] = simulate_closed_loop(
        DistillationColumn(), ctrl, ref, label=name, **kw
    )
    print(f"{name:26s} RMSE y1, y2 = {np.sqrt(runs[name].mse).round(5)}")

```

!

Figure 12.3. The multivariable fuzzy MPC and the linear MPC on the reference sequence of the first edition.

!

Figure 12.4. Random set points over a wide range of impurities: the operating-point-dependent model of the fuzzy MPC pays off.

The control of distillation columns, including the failure of decentralized control on ill-conditioned columns, is discussed in Skogestad’s tutorial [[17](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@skogestad:1997)].

In a nutshell: Multivariable fuzzy MPC

- MIMO local models from shared rules; matrix step responses; one QP for all inputs.
- The interaction model changes with the operating point.
- Single-loop controllers fight each other on interacting processes and cannot coordinate moves in the low-gain direction.

### Questions

1.
Write the size of the dynamic matrix for m inputs, q outputs, Hp1=1, Hp and Hc.

2.
Why would two single-loop PI controllers fight each other on the column?

3.
Why is the linear controller slightly better under feed disturbances? What would you change in the identification experiment?
