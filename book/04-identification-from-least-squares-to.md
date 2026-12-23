# 4 Identification: from least squares to prior knowledge

> Part II turns data and knowledge into fuzzy models. This chapter lays the foundation for all identification methods of the book.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html

## Chapter 4
Identification: from least squares to prior knowledge

Part II turns data and knowledge into fuzzy models. This chapter lays the foundation for all identification methods of the book. It first states the identification problem in the general form used in system identification [[14](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@ljung:1999)]: a set of data, a set of candidate models, a criterion that measures how well a model explains the data, and the estimate that minimizes the criterion. It then solves the problem for models that are linear in their parameters, which gives the method of least squares, and states the general nonlinear problem. Fuzzy models sit in between: with fixed antecedents they are linear in their consequent parameters, which can therefore be estimated in one step, either globally, for the best fit of the whole model, or locally, rule by rule, for rules that keep their meaning. Both are derived, implemented by hand and compared on examples. The recursive version of least squares follows. Only then, once the unconstrained methods are understood, does the chapter add prior knowledge: stability, gains, settling times, steady states, structure and monotonicity become linear constraints, and identification becomes a quadratic program. The antecedents themselves, the fuzzy sets and the rules, are the subject of Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005).

### 4.1 The identification problem

The ingredients. System identification builds a mathematical model of a dynamic system from observed data. Following Ljung [[14](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@ljung:1999)], it has four ingredients.

1.
The data. A record ZN of the input–output pairs u(k), y(k), k=1,…,N, obtained from normal operation or from a dedicated experiment.

2.
The model set. A family of candidate models parameterized by a vector 𝜃, written as predictors: a model is a rule that computes the output from past data, ŷ(k|𝜃)=g(φ(k),𝜃), where φ(k) is the regressor of Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003). The structure of g, the choice of the regressors and the number of parameters define the model set; for a fuzzy model they include the scheduling variables, the rules and the form of the consequents.

3.
The criterion. A measure of how well a model explains the data. Almost always it is built from the prediction errors𝜀(k,𝜃)=y(k)−ŷ(k|𝜃), the parts of the output the model cannot explain, and the most common choice is the mean squared error

| VN(𝜃)=1N∑k=1N𝜀(k,𝜃)2. | (4.1) |
|---|---|

4.
The estimate. The parameter vector that minimizes the criterion, 𝜃^N= arg ⁡min ⁡𝜃VN(𝜃).

The estimate is then validated: the model is tested on data not used for the estimation, in the way it will be used (for control, in simulation, example [3.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-74002r2)), and checked against what is known about the process. If it fails, the model set, the data or the criterion is changed, and the loop is repeated (fig. [4.1]).

![Figure 4.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web34x.svg)

Figure 4.1. The system identification loop. Prior knowledge shapes the experiment, the model set and the criterion; the estimate minimizes the criterion; validation decides whether the loop is repeated.

The information available. The three sources of information of Chapter [1](https://complexsystemsintelligence.github.io/fuzzymbc/book/01-control-models-and-fuzzy-systems.html#x5-140001) enter at different points of the loop. Measured data enter through ZN. Physical and expert knowledge shape the model set (which regressors, which scheduling variables, which structure) and, as this chapter shows, can also restrict the parameters directly. Identification data rarely cover all operating regions, and in the regions they cover the excitation may be weak: the process was kept near a few set points, the inputs moved little, feedback made inputs and outputs correlated. A model that only minimizes the criterion may then fit the data but contradict what is known about the process: unstable local dynamics, gains of the wrong sign, a non-monotonic steady state. The goal of this chapter is therefore, in the end, to fit the data as well as possible, subject to what we know [[23](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:prior)].

Designing the experiment. The data should excite the process over the whole operating range and at the frequencies the controller will act on. For nonlinear processes a common choice is the amplitude-modulated pseudo-random binary signal (APRBS): steps of random amplitude held for random times (fig. [4.2]). Short holds excite the fast dynamics, long holds let the process settle and reveal the steady state; the random amplitudes cover the operating range. Every example of the book that generates data uses a signal of this kind.

![Figure 4.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web35x.svg)

Figure 4.2. An amplitude-modulated pseudo-random binary signal (APRBS) excites a nonlinear process at different operating points and frequencies.

### 4.2 Linear regression and least squares

The linear regression. The simplest and most important model sets are linear in their parameters:

| ŷ(k\|𝜃)=φ(k)T𝜃. | (4.2) |
|---|---|

The ARX model of Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003) is of this form, with the regressor of past outputs and inputs and the parameter vector 𝜃=[a1,…,ana,b1,…,bnb]T; a constant term is included by appending a one to the regressor. The word “linear” refers to the parameters, not to the data: the regressor may contain any fixed nonlinear functions of past data, as it will for fuzzy models.

The least-squares estimate. Stacking the N samples row by row gives the output vector y=[y(1),…,y(N)]T and the regression matrix Φ with rows φ(k)T. The criterion ([4.1]) becomes a quadratic function of 𝜃,

| VN(𝜃)=1N‖y−Φ𝜃‖2=1N(yTy−2yTΦ𝜃+𝜃TΦTΦ𝜃). | (4.3) |
|---|---|

Setting its gradient to zero gives the normal equations and their solution, the least-squares estimate,

| ΦTΦ𝜃^=ΦTy,𝜃^=(ΦTΦ)−1ΦTy. | (4.4) |
|---|---|

Geometrically, Φ𝜃^ is the orthogonal projection of the output vector onto the space spanned by the columns of Φ: the residual y−Φ𝜃^ is orthogonal to every regressor. No iteration is needed, and the minimum is unique if Φ has full column rank.

Properties. If the data were generated by y(k)=φ(k)T𝜃0+e(k) with white noise e of variance σ2, uncorrelated with the regressors, the estimate is unbiased, E𝜃^=𝜃0, and its covariance is

| Cov𝜃^=σ2(ΦTΦ)−1. | (4.5) |
|---|---|

The matrix ΦTΦ measures the information the data contain about each direction of the parameter space. If the input did not move enough, some combination of parameters is poorly determined, ΦTΦ is nearly singular, and the estimate is uncertain in that direction; this is the formal meaning of persistent excitation. The covariance will return in the recursive estimate and in the use of prior knowledge. Two caveats matter for dynamic models: when the noise is not white (ARMAX, output error), the past outputs in the regressor are correlated with the noise and the ARX estimate is biased; and when the data come from a closed loop, the input is correlated with past noise through the controller.

Weighted least squares. If the samples deserve different confidence, the criterion weights them, ∑ ⁡kwk𝜀(k)2= ‖y−Φ𝜃‖W2 with W= diag ⁡(w1,… ⁡,wN), and the estimate is 𝜃^=(ΦTWΦ)−1ΦTWy. Weighted least squares is the key to the local estimation of fuzzy models below. 

Example 4.1: A local ARX model of the two-tank process (first edition, Example 4.1)

A second-order ARX model of the two-tank process is identified from small steps around an operating point. The regressors are built, a column of ones is appended for the constant term, and the normal equations ([4.4]) are solved:

```
Phi, target, lag = make_regressors(y, u, na=2, nb=1, nk=1)
X = np.column_stack([Phi, np.ones(len(Phi))])
theta = np.linalg.solve(X.T @ X, X.T @ target[:, 0])
arx = ARXModel(A=theta[:2], B=theta[2:3], c=theta[3], nk=1)
# one Gauss-Newton step from an arbitrary point gives the same estimate
theta0 = rng.normal(size=4)
theta_gn = theta0 + np.linalg.solve(
    X.T @ X, X.T @ (target[:, 0] - X @ theta0)
)
print(
    "theta =",
    np.round(theta, 5),
    " |GN - LS| =",
    float(np.max(np.abs(theta_gn - theta))),
)
print("static gain of the ARX model:", float(arx.dcgain[0, 0]))

```

The estimated model has the static gain 6.282; the gain of the analytic linearization of the process at the operating point is 6.325 (fig. [4.3]). The code also shows that one Gauss–Newton step from an arbitrary starting point lands exactly on the least-squares estimate: for a model linear in its parameters, the quadratic criterion is minimized in one step. Near one operating point, least squares and a linear model are all one needs.

!

Figure 4.3. A linear ARX model identified by least squares around an operating point reproduces the small-signal behavior of the two-tank process.

### 4.3 The nonlinear identification problem

When the predictor is a nonlinear function of the parameters, ŷ(k|𝜃)=g(φ(k),𝜃), the criterion ([4.1]) is no longer quadratic, and its minimum has no closed form. It is found by iterative optimization. The Gauss–Newton method linearizes the predictor around the current estimate, g(φ,𝜃+Δ𝜃)≈g(φ,𝜃)+J(k)Δ𝜃 with the gradient J(k)=∂g∕∂𝜃, solves the resulting linear least-squares problem for the step Δ𝜃, and repeats. Nonlinear identification therefore needs a starting point, may converge to a local minimum, and costs many evaluations of the model; neural networks are trained this way.

A fuzzy model has two kinds of parameters (fig. [4.4]). The parameters of the antecedents, the centers and widths of the membership functions, enter the predictor nonlinearly. The parameters of the consequents enter linearly ([2.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-54001r6)). The problem is therefore separable: for fixed antecedents the consequents follow from linear least squares in one step. Almost all identification methods for fuzzy models exploit this. They determine the antecedents first, from knowledge, by partitioning the operating range or by clustering the data (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)), and then estimate the consequents as described in the rest of this chapter. The two steps can be alternated, or all parameters can be refined together by gradient methods (Chapter [9](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1860009)).

![Figure 4.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web36x.svg)

Figure 4.4. The separable structure of fuzzy model identification. Once the antecedents are fixed, the normalized degrees of fulfillmentβi(k)are known numbers for every sample, and the consequents are estimated by linear least squares.

### 4.4 Least squares for fuzzy models: global and local

#### The regression form

Let the antecedents be fixed, so that the normalized degrees of fulfillment βi(k)=βi(z(k)) are known numbers for every sample. Write the extended regressor φe(k)=[φ(k)T1]T and the consequent parameters of rule i as 𝜃i (the coefficients of the local model and its offset). The model output ([2.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-54001r6)) is

| ŷ(k)=∑i=1cβi(k)φe(k)T𝜃i=[β1(k)φe(k)T⋯βc(k)φe(k)T]𝜃, | (4.6) |
|---|---|

with the stacked parameter vector 𝜃=[𝜃1T,…,𝜃cT]T. This is a linear regression ([4.2]) with a larger regressor, in which each block is the original regressor weighted by the degree of fulfillment of one rule. Stacking the N samples row by row gives the regression matrix Φg (fig. [4.5]).

![Figure 4.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web37x.svg)

Figure 4.5. The regression matrix of global least squares for three rules: each block of columns is the extended regressor weighted by the degree of fulfillment of one rule.

#### Global least squares

Global least squares minimizes the prediction error of the whole model,

| Jg(𝜃)=∑k=1N(y(k)−∑iβi(k)φe(k)T𝜃i)2=‖y−Φg𝜃‖2, | (4.7) |
|---|---|

with the solution 𝜃^=(ΦgTΦg)−1ΦgTy. All rules are estimated together, and they cooperate: where two rules overlap, the data can be explained by many combinations of their parameters, and the estimate picks the combination that fits best, regardless of what each rule means alone. The result is the most accurate model the antecedents allow, with rules that are basis functions rather than local models (the global interpretation of Section [2.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-570002.9)). Since the regressor has c times as many columns as the local model, global estimation also needs more data and is more sensitive to poorly excited regions.

#### Local (weighted) least squares

Local least squares fits every rule as a local model of the data in its own region, weighted by its degree of fulfillment:

| Jl(𝜃)=∑i=1c∑k=1Nβi(k)(y(k)−φe(k)T𝜃i)2. | (4.8) |
|---|---|

The problem decouples into c separate weighted least-squares problems,

| 𝜃^i=(ΦeTWiΦe)−1ΦeTWiy,Wi=diag⁡(βi(1),…⁡,βi(N)), | (4.9) |
|---|---|

each of the size of the local model. Each rule is fitted as if it were alone, to the data it is responsible for: samples deep in its region count fully, samples at its border count little, samples outside not at all. The rule therefore approximates the local behavior of the process, its local linearization, and the model may be read and linearized in the LPV way. The price is a larger output error, because the rules do not compensate each other where they overlap.

Combined objective. The two can be mixed, J=(1−ω)Jg+ωJl with 0≤ω≤1, trading accuracy for interpretability. 

Example 4.2: Global and local least squares, by hand and with the package

The function y=2tanh ⁡x+0.3x is modeled with four rules on a Ruspini partition with peaks at −3,−1,1,3 from 300 noisy samples. The normalized degrees of fulfillment are computed, and both estimates are obtained directly from ([4.7]) and ([4.9]):

```
peaks = np.array([-3.0, -1.0, 1.0, 3.0])
var = LinguisticVariable.ruspini("x", peaks)
B = var.membership(x)  # N x c degrees beta_i(k)
Xe = np.column_stack([x, np.ones_like(x)])  # regressor [x, 1]
# global LS: one regression, weighted regressors
Phi_g = np.hstack([B[:, [i]] * Xe for i in range(len(peaks))])
theta_g = np.linalg.lstsq(Phi_g, y, rcond=None)[0].reshape(-1, 2)
# local LS: one weighted regression per rule
theta_l = np.array(
    [
        np.linalg.lstsq(
            Xe * np.sqrt(B[:, [i]]), y * np.sqrt(B[:, i]), rcond=None
        )[0]
        for i in range(len(peaks))
    ]
)
print("slopes, global:", np.round(theta_g[:, 0], 2))
print("slopes, local: ", np.round(theta_l[:, 0], 2))
print("tangents:      ", np.round(df(peaks), 2))

```

The global estimate has the slopes 0.88, 1.05, 1.06, 0.83 at the four peaks, the local estimate 0.45, 1.28, 1.21, 0.43, and the true tangents are 0.32, 1.14, 1.14, 0.32: the local rules follow the curve, the global rules level it out. The package computes the same numbers:

```
ant = RuleAntecedent([var])
models = {
    est: TSModel(antecedent=ant, estimation=est).fit(x[:, None], y)
    for est in ("global", "local")
}
for est, theta in (("global", theta_g), ("local", theta_l)):
    m = models[est]
    same = np.allclose(m.coef_[:, 0, 0], theta[:, 0]) and np.allclose(
        m.intercept_[:, 0], theta[:, 1]
    )
    rmse = np.sqrt(np.mean((m.predict(x[:, None]) - y) ** 2))
    print(f"{est}: same as by hand: {same}, output RMSE {rmse:.4f}")

```

The global model fits the function better (error 0.04895 against 0.2091), but the slopes of its rules are wrong (slope error 0.3808 against 0.1136, fig. [4.6]). If the model is only used to predict, the global estimate is better; if its rules are read, constrained or used as local linear models by a controller, the local estimate is the right one. The local interpretation of the rules is a property of the estimation, not of the model structure.

!

Figure 4.6. Global and local least squares. (a) The four normalized degrees of fulfillment. (b) The globally estimated model: a good fit, but rules (solid) that differ from the tangents (dotted). (c) The locally estimated model: rules close to the tangents, a larger output error between them.

### 4.5 Recursive least squares

When the model must follow a changing process, or data arrive one sample at a time, the estimate is updated at every sample instead of being recomputed from all data. Recursive least squares (RLS) does this exactly: it propagates the estimate 𝜃k and the matrix Pk, proportional to its covariance ([4.5]), with a forgetting factor λf≤1:

| 𝜃k=𝜃k−1+Pk−1φk(yk−φkT𝜃k−1)λf+φkTPk−1φk,Pk=1λf(Pk−1−Pk−1φkφkTPk−1λf+φkTPk−1φk). | (4.10) |
|---|---|

The update corrects the previous estimate in proportion to the new prediction error; the gain is large in the directions where P is large, that is, where the parameters are still uncertain. With λf=1 and a large initial P0 the recursion gives the same result as batch least squares. With λf<1 old data are discounted geometrically, and the estimator effectively remembers the last 1∕(1−λf) samples. For fuzzy models RLS runs on the regressor ([4.6]) of the global objective, or once per rule with the weights βi(k) for the local objective. 

Example 4.3: Following a change of gain

The first-order process y(k)=0.8y(k−1)+bu(k−1)+e(k) doubles its gain at k=400, b changing from 0.2 to 0.4. RLS is run sample by sample, written out as ([4.10]) and checked against the package function:

```
Phi = np.column_stack([y[:-1], u[:-1]])  # [y(k-1), u(k-1)]
t = y[1:]
history = {}
for lam in (1.0, 0.98):
    theta, P = np.zeros(2), 1e4 * np.eye(2)
    est = 
    for phi, tk in zip(Phi, t):  # one update per sample
        Pphi = P @ phi
        gain = Pphi / (lam + phi @ Pphi)
        theta = theta + gain * (tk - phi @ theta)
        P = (P - np.outer(gain, Pphi)) / lam
        est.append(theta.copy())
    history[lam] = np.array(est)
    ref, _ = recursive_least_squares(
        Phi, t, forgetting=lam, theta0=np.zeros(2), P0=1e4
    )
    print(
        f"lambda={lam}: a={theta[0]:.3f}, b={theta[1]:.3f}, "
        f"package: {np.round(ref, 3)}"
    )

```

Without forgetting the estimate of b creeps towards the new value and reaches only 0.2389 after 400 samples, because the old data still count as much as the new ones; with λf=0.98 it reaches 0.4054 within some fifty samples, at the price of more noise in the estimates (fig. [4.7]).

!

Figure 4.7. Recursive least squares estimates of the two parameters of a first-order process whose gain doubles atk=400, without and with forgetting.

### 4.6 Prior knowledge as linear constraints

The methods so far use only data. Consider again the local SISO ARX model of rule i,

| y(k)=ai,1y(k−1)+⋯+ai,nay(k−na)+bi,1u(k−nd)+⋯+bi,nbu(k−nd−nb+1)+ci, | (4.11) |
|---|---|

with 𝜃i=[ai,1,…,ai,na,bi,1,…,bi,nb,ci]T. The properties of Section [3.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-77000doc), stability, gain, time constant and steady state, are functions of these parameters, and many of them can be written as linear inequalities (table [4.1]). This is what makes prior knowledge usable in identification: a linear inequality on the parameters keeps the estimation a convex problem.

Table 4.1. Prior knowledge and the corresponding linear constraints on the parameters of a local ARX model.

| knowledge | linear constraints on𝜃i |
|---|---|
| stability,na=1 | −1<ai,1<1(with0≤ai,1: no sign changes) |
| stability,na=2 | ai,2>−1,ai,1+ai,2<1,ai,2−ai,1<1 |
| sign of the gain | ∑ ⁡jbi,j≥0(with stability) |
| gain in[Kmin ⁡,Kmax ⁡] | ∑ ⁡jbi,j−Kmin ⁡(1−∑jai,j)≥0,∑ ⁡jbi,j−Kmax ⁡(1−∑jai,j)≤0 |
| time constant in[Tmin ⁡,Tmax ⁡],na=1 | e−Ts∕Tmin ⁡≤ai,1≤e−Ts∕Tmax ⁡ |
| steady stateysatus | ys,min ⁡(1−∑ ⁡jai,j)≤us ∑jbi,j+ci≤ys,max ⁡(1−∑jai,j) |
| Hammerstein structure | ai,j=al,jfor all rulesi,l(equality) |
| monotone grid model | consequents increase along the terms of an input |
|  |

Stability.

For first-order models the strict Schur region is an open interval. For second-order models it is the interior of a triangle in the (a1,a2) plane, described by three strict linear inequalities (fig. [4.10]). The strictness matters: the closed triangle contains polynomials with a root on the unit circle, for instance a1=1, a2=0, whose static gain ∑ ⁡jbj∕(1−∑jaj) is undefined. fuzzymbc therefore imposes the inequalities with a small margin (stable="exact"). For higher orders the stability region is not convex. The first edition used linear inequalities obtained from the bilinear transformation z=(1+s)∕(1−s) and from a shifted polynomial (stable="book"). These legacy conditions impose additional restrictions and may admit complex poles; for orders above two they are not even sufficient (example [4.5]). We use them as a screening step and check the roots of every fitted polynomial explicitly (rule_poles). Stable local models do not make the fuzzy model stable either: the interpolation of stable rules can be unstable, and Section [15.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/15-stability-analysis-and-parallel-distributed.html#x21-26400015.2) gives the tools that do prove it.

Static gain.

With stability, 1−∑ ⁡jai,j>0, so Kmin ⁡≤∑ ⁡jbi,j∕(1−∑jai,j)≤Kmax ⁡ becomes two linear inequalities after multiplication by the positive denominator.

Settling time.

For first-order models the pole is ai,1=e−Ts∕Ti, so bounds on the time constant are bounds on ai,1. For second-order models a bound on the pole radius gives linear conditions on (ai,1,ai,2).

Steady state.

The equilibrium output of rule i at the input us is (us∑ ⁡jbi,j+ci)∕(1−∑jai,j); bounds on it are linear after multiplication by 1−∑ ⁡jai,j.

Structure.

A Hammerstein process has the same dynamics in every operating point: the autoregressive coefficients of all rules are equal (equality constraints).

Monotonicity.

In a zero-order grid model, neighboring consequents must increase (or decrease) along an axis (grid_monotonicity); in a Delaunay model the gradients of the simplices are bounded (Chapter [6](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1500006)).

Constraints may be global (the same for every rule) or local: the gain and the time constant of a tank grow with the level, K∝h and T∝h, so every rule gets its own interval, computed at the peak of its antecedent set.

### 4.7 Constrained estimation by quadratic programming

With the constraints collected as G𝜃≤h and Ge𝜃=he, the identification is the quadratic program

| min⁡𝜃𝜃TΦTΦ𝜃−2yTΦ𝜃subject toG𝜃≤h,Ge𝜃=he, | (4.12) |
|---|---|

where Φ is the regression matrix of the chosen objective (for the local objective, the block-diagonal stack of the weighted local problems). Its solution is unique when Φ has full column rank. Geometrically (fig. [4.8]), the level sets of the least-squares cost are ellipsoids around the unconstrained estimate, elongated in the directions that the data determine poorly ([4.5]). When the unconstrained estimate violates the knowledge, the constrained estimate is the point of the feasible region on the smallest ellipsoid. It differs from the unconstrained estimate mostly along the elongated axes: knowledge supplies exactly the information that the data lack.

![Figure 4.8](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web38x.svg)

Figure 4.8. Constrained least squares. The contours of the least-squares cost are elongated in the directions the data determine poorly; the constrained estimate moves along these directions into the region allowed by prior knowledge.

fuzzymbc solves ([4.12]) with OSQP [[24](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@stellato:2020)], after equilibrating the constraint rows and with solution polishing, which gives the accuracy that parameter estimation needs (algorithm [4.1]).

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web39x.svg)

Recursive estimation with constraints. RLS ([4.10]) does not handle constraints, but its matrix P tells how well each direction of the parameter space is determined. The constrained estimate closest to the recursive estimate in the metric P−1,

| min⁡𝜃(𝜃−𝜃^k)TPk−1(𝜃−𝜃^k)subject to the constraints, | (4.13) |
|---|---|

moves the poorly determined directions and keeps the well determined ones, the recursive counterpart of fig. [4.8] (project_onto_constraints). With equality constraints only, the solution is explicit. This projection is the basis of the adaptive grey-box controller of Chapter [14](https://complexsystemsintelligence.github.io/fuzzymbc/book/14-adaptive-grey-box-predictive-control.html#x20-25200014) and of the projection algorithm for fuzzy Hammerstein models (Chapter [7](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1610007)).

In fuzzymbc. The functions of fuzzymbc.identify implement the chapter:

fuzzymbc.identify

estimate_consequents(B, X, Y, estimation, local_weight, constraints): least squares under constraints; LinearConstraints(A, b, Aeq, beq), added with +; arx_constraints(n_rules, na, nb, stable, gain, settling, steady_state, hammerstein, ...); grid_monotonicity; recursive_least_squares; project_onto_constraints. A TSModel takes the constraints as constraints=..., or as a function of the model when they depend on its antecedents.



Example 4.4: Prior knowledge for a Hammerstein system (first edition, Example 4.2)

A two-rule fuzzy model of the Hammerstein system of example [3.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-77003r3) is identified from noisy data, once without and once with the knowledge that the process has one common dynamics (equal autoregressive coefficients in all rules) and is stable:

```
# layout of every rule: [a1, b1, c] for y(k) = a1 y(k-1) + b1 u(k-1) + c
prior = arx_constraints(
    n_rules=2, na=1, nb=1, stable="exact", hammerstein=True
)
cases = {
    "global": TSModel(
        antecedent=ant, antecedent_features=[1], estimation="global"
    ),
    "global + prior knowledge": TSModel(
        antecedent=ant,
        antecedent_features=[1],
        estimation="global",
        constraints=prior,
    ),
    "local": TSModel(
        antecedent=ant, antecedent_features=[1], estimation="local"
    ),
}
models = {
    name: FuzzyNARX(ts, na=1, nb=1).fit(u, y) for name, ts in cases.items()
}
for name, m in models.items():
    print(f"{name}:\n{m.model_.describe()}")

```

Without the constraints the global estimate gives the two rules different dynamics (a1,1=0.9012 and a2,1=0.8842), although the process has one pole, 0.9. With them the dynamics are common (ai,1=0.8925) and the steady state stays accurate (maximal error 0.1733, fig. [4.9]). One equality constraint, a1,1=a2,1, removes a freedom that the data could not resolve.

!

Figure 4.9. Prior knowledge (common dynamics, stability) removes the physically meaningless freedom of the global estimate; the smoothed blend of the two linearizations is shown for reference.



Example 4.5: Stability as linear constraints (first edition, Example 4.4)

For a second-order local model the three strict inequalities of table [4.1] describe the stability triangle exactly. The example draws random parameter pairs and checks them against the poles:

```
G_exact, h_exact = stability_conditions(2, "exact")
G_book, h_book = stability_conditions(2, "book")
in_exact = np.all(a @ G_exact.T <= h_exact, axis=1)
in_book = np.all(a @ G_book.T <= h_book, axis=1)

```

For all pairs the exact triangle coincides with stability (yes). Every pair inside the more restrictive conditions of the first edition is stable (yes), but these conditions do not exclude oscillation: 65 % of the admitted pairs have complex poles, for instance a=(0.3,−0.1) with the poles 0.15±0.278i (fig. [4.10]). For higher orders the legacy conditions lose even their stability guarantee. The fourth-order polynomial with a=(2,−2.98,1.98,−0.494) satisfies all of them with the margin 0.004, yet its poles 0.5±1.199i and 0.5±0.207i have the spectral radius 1.2989. This is why the roots of every fitted polynomial are checked after a constrained estimation.

!

Figure 4.10. The stability triangle of a second-order local model is described exactly by three strict linear inequalities; the conditions of the first edition select an inner part of it, which still contains complex poles.



Example 4.6: Measured data and prior knowledge: the liquid level rig (first edition, Examples 4.5–4.6)

Six rules on the level of the lower tank of the laboratory rig carry second-order local models. The 1400 measured samples are fitted three times: without constraints, with stability and gain constraints, and in addition with settling-time constraints that encode the first-principles knowledge T∝h:

```
n_rules, Ts = 6, 2.5
free = estimate_consequents(B, X, Y, "global")
c1 = arx_constraints(
    n_rules, na=2, nb=1, stable=True, gain=(0.0, 2.5), sign_pattern=True
)
cons1 = estimate_consequents(B, X, Y, "global", constraints=c1)
c2 = arx_constraints(
    n_rules,
    na=2,
    nb=1,
    stable=True,
    gain=(0.0, 2.5),
    sign_pattern=True,
    settling=([15, 40, 60, 70, 80, 80], [30, 60, 100, 120, 140, 140], Ts),
)
cons2 = estimate_consequents(B, X, Y, "global", constraints=c2)

```

The estimates are compared with three measured step responses not used for identification (fig. [4.11]). The unconstrained estimate violates the stability and gain conditions; the constrained estimates satisfy them; the settling-time constraints reduce the step-response error at the three levels from 1.157, 0.9133, 1.054 to 0.07000, 0.2003, 0.07890. The fit to the identification data is almost the same: the information missing from the data is supplied by knowledge.

!

Figure 4.11. Measured step responses of the liquid level rig at three levels and the responses of the local models: settling-time constraints derived from first principles make the local dynamics right.



Example 4.7: A monotone model of the gas furnace (first edition, Example 4.8)

A 4×4 zero-order grid model of the measured Box–Jenkins gas furnace data [[3](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@box:1970)] is identified without and with monotonicity constraints:

```
free = TSModel(
    n_sets=[4, 4],
    order=0,
    estimation="global",
    feature_names=["u(k-2)", "y(k)"],
).fit(X, y)
mono = grid_monotonicity(
    [4, 4], min_step=[0.25, 0.25], increasing=[False, True]
) + bounds_constraints(16, y.min(), y.max())
constrained = TSModel(
    n_sets=[4, 4],
    order=0,
    estimation="global",
    constraints=mono,
    feature_names=["u(k-2)", "y(k)"],
).fit(X, y)

```

Without constraints it fits slightly better (MSE 0.1510 against 0.1594), but the unconstrained surface has a physically impossible shape in the rules that see few data; the monotone surface is physically sound (fig. [4.12]).

!

Figure 4.12. Without constraints the rules with few data take arbitrary values (a); monotonicity constraints give a physically sound surface at almost the same fit (b).

In a nutshell: Identification with prior knowledge

- Identification: data ZN, a model set of predictors ŷ(k|𝜃), a criterion VN(𝜃) built from prediction errors, the estimate 𝜃^N= arg ⁡min ⁡VN, and validation.
- Models linear in their parameters are estimated by least squares in one step; the covariance σ2(ΦTΦ)−1 shows which directions the data determine.
- Fuzzy models are separable: with fixed antecedents the consequents are a linear regression. Global LS predicts best; local weighted LS keeps the rules as local linearizations.
- RLS updates the estimate sample by sample; forgetting lets it follow changes.
- Stability, gain, settling time, steady state, structure and monotonicity are linear constraints on the consequents; the constrained estimate is a QP that changes the estimate mainly in the directions the data do not determine.

### Questions

1.
Derive the normal equations ([4.4]) from the criterion ([4.1]).

2.
Write the regression matrix of local least squares for one rule. Why does local estimation decouple into independent problems?

3.
In example [4.2], why are the slopes of the outer global rules too large and those of the inner rules too small?

4.
A first-order rule has the pole a=0.98 at Ts=2 s. Which time constant does it represent? Write the constraint that bounds the time constant between 60 and 120 s.

5.
Why does a gain constraint need the stability constraint to be linear?

6.
In fig. [4.8], why does the constrained estimate move mainly along the long axis of the ellipses?
