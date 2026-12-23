# 15 Stability analysis and parallel distributed compensation

> Predictive control gives performance and constraint handling but no a priori stability guarantee for the nonlinear closed loop.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/15-stability-analysis-and-parallel-distributed.html

## Chapter 15
Stability analysis and parallel distributed compensation

Predictive control gives performance and constraint handling but no a priori stability guarantee for the nonlinear closed loop. The linear-matrix-inequality (LMI) approach to TS models, developed by Tanaka and Wang and not covered by the first edition, gives such guarantees. This chapter first shows, with a small example, why stable rules do not guarantee a stable model, and how a common Lyapunov function settles the question. It then shows how the rule-wise state-space models of a fuzzy NARX model enter the LMIs of quadratic stability and of parallel distributed compensation, and compares the resulting controller with the fuzzy MPC.

### 15.1 Why stability must be analyzed

Stable rules are not enough. It is tempting to conclude that a TS model whose local models are all stable is stable itself. It is not. The model x(k+1)=∑ ⁡iβi(z)Fix(k) is a time-varying linear system whose matrix moves between the local matrices as the weights change, and products and convex combinations of stable matrices need not be stable. The eigenvalues of a matrix say how its powers behave, not how products of different matrices behave: a state that one local model contracts in one direction may be stretched by the other in another direction, and alternating between them can make it grow (example [15.1]). The same happens in closed loop: local controllers that stabilize their own local models may fail when they are blended.

Lyapunov functions. A way out is to look for a function of the state that decreases along every possible trajectory. A quadratic function V(x)=xTPx with P≻0 is an energy-like measure of the distance from the equilibrium; if it decreases at every step whatever the weights, the state must converge to zero. Because V(x(k+1))−V(x(k)) is a convex function of the weights, it is enough to require the decrease for every local model separately: if one P, a common quadratic Lyapunov function, works for all rules, it works for every blend of them. Searching for such a P is a convex feasibility problem, a set of linear matrix inequalities (LMIs), which interior-point solvers decide reliably. The approach goes back to Tanaka and Sugeno and was developed systematically by Tanaka and Wang [[56](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@tanaka:2001)]; it was not covered by the first edition. 

Example 15.1: Stable rules, unstable fuzzy model

Two local models with spectral radius 0.9000 each are blended with equal weights, and the norm of the state is followed for 30 samples:

```
F1 = np.array([[0.9, 0.0], [1.6, 0.2]])
F2 = np.array([[0.2, 1.6], [0.0, 0.9]])
rho = lambda F: np.max(np.abs(np.linalg.eigvals(F)))  # spectral radius
print(f"rho(F1) = {rho(F1):.2f}, rho(F2) = {rho(F2):.2f}")
print(f"rho(0.5 F1 + 0.5 F2) = {rho(0.5 * F1 + 0.5 * F2):.2f}")
x = {"rule 1 only": [np.ones(2)], "rule 2 only": [np.ones(2)],
     "blend 0.5/0.5": [np.ones(2)]}
for k in range(30):
    x["rule 1 only"].append(F1 @ x["rule 1 only"][-1])
    x["rule 2 only"].append(F2 @ x["rule 2 only"][-1])
    x["blend 0.5/0.5"].append((0.5 * F1 + 0.5 * F2) @ x["blend 0.5/0.5"][-1])
print("common Lyapunov function:", common_lyapunov([F1, F2]) is not None)

```

Each rule alone is stable, but the blend has spectral radius 1.350 and its state grows (fig. [15.1]); a common quadratic Lyapunov function is not found. For a second pair of local models the LMI solver finds one, which proves stability for every weighting of the two rules:

```
F3 = np.array([[0.5, 0.0], [0.3, 0.8]])
F4 = np.array([[0.6, 0.2], [0.0, 0.7]])
P = common_lyapunov([F3, F4])
print("P =", np.round(P, 3))
for F in (F3, F4):  # F^T P F - P must be negative definite
    print(np.round(np.linalg.eigvalsh(F.T @ P @ F - P), 4))

```

The eigenvalues of FiTPFi−P are negative for both rules, so V decreases along both and along every blend.

!

Figure 15.1. Two stable rules and their equal-weight blend: the state of each rule decays, the state of the blend grows.

### 15.2 Quadratic stability

For the discrete-time TS model x(k+1)=∑ ⁡iβi(z)Fix(k) with βi≥0, ∑ ⁡iβi=1, the existence of P≻0 with

| FiTPFi−P≺0,i=1,…,c, | (15.1) |
|---|---|

is sufficient for global asymptotic stability [[56](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@tanaka:2001)]. The condition is sufficient but not necessary: a fuzzy model may be stable without a common quadratic Lyapunov function, and less conservative tests use piecewise or fuzzy (weight-dependent) Lyapunov functions. The local ARX models of a fuzzy NARX model give the matrices Fi through the realization of Section [3.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-800003.5) (rule_state_space); the affine terms of the rules are excluded, so the analysis concerns deviations around an equilibrium.

![Figure 15.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web76x.svg)

Figure 15.2. Parallel distributed compensation: every rule of the model gets a local state-feedback gain, and the gains are blended with the weights of the model.

### 15.3 Parallel distributed compensation

The controller. The PDC controller (fig. [15.2]) mirrors the structure of the model: every rule gets a local state-feedback gain Ki, and the gains are blended with the same weights as the model, u=−∑ ⁡iβi(z)Kix. The rules of the controller read “IF z is Ai THEN u=−Kix”, so the controller is itself a TS system, designed rule by rule but analyzed as a whole.

The closed loop. Substituting the controller into the model gives

| x(k+1)=∑i=1c∑j=1cβiβj(Fi−GiKj)x(k), | (15.2) |
|---|---|

a TS system whose “rules” are all pairs (i,j): the model of rule i controlled by the gain of rule j. The cross terms i≠j appear because the controller and the model blend at the same time; they are grouped in pairs, Fi−GiKj+Fj−GjKi, because βiβj=βjβi.

From a nonlinear to a linear matrix inequality. The quadratic stability condition for the closed loop, (Fi−GiKj)TP(Fi−GiKj)−P≺0, contains products of the unknowns P and Kj and is not convex. Two steps make it an LMI: the change of variables X=P−1, Mi=KiX, and the Schur complement, which turns the quadratic term into a block matrix. With a decay rate α≤1, which requires V to shrink at least by the factor α2 per sample, the conditions become [[56](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@tanaka:2001)]:

| [α2X(FiX−GiMi)T]≻0,[α2XTijT]≽0, | (15.3) |
|---|---|

with Tij=12(FiX−GiMj+FjX−GjMi) for i<j, and a decay rate α≤1. Among the feasible solutions fuzzymbc returns the one that minimizes ∑ ⁡i∥Mi∥F with X≽I; with Ki=MiX−1 this keeps the gains moderate, but it is not a minimum-norm criterion on the Ki themselves. An LMI solver works to a tolerance, so its answer is checked afterwards in the original variables: with Dij=12[(Fi−GiKj)+(Fj−GjKi)], the largest eigenvalue of DijTPDij−α2P must be negative on the diagonal and must not exceed the round-off tolerance for i≠j (pdc_certificate). This check is not a formality: for the five-rule model of example [15.2] with α=0.97 the first-order solver SCS reported “optimal” while two diagonal blocks had positive eigenvalues of about 3×10−4; an interior-point solver (CLARABEL, the default of fuzzymbc) meets the conditions. Rules that the identification data never activated are removed before the design: their parameters carry no information, and their LMIs would constrain the gains of the others for nothing. The certificate covers the homogeneous model x(k+1)=∑ ⁡βiβj(Fi−GiKj)x(k) only. Around a set point the controller acts on the deviation from the equilibrium of the fuzzy model, u=ur−∑ ⁡iβiKi(x−xr). Input saturation and the affine terms of the rules are outside the guarantee; the simulation checks them. The local models of a fuzzy NARX model are not in state-space form; the realization with measured states of Section [3.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-800003.5) provides the matrices Fi, Gi, with the past outputs and inputs as states, so the state feedback is in fact an output feedback on measured signals (rule_state_space).

In fuzzymbc.common_lyapunov and pdc_gains solve the LMIs with cvxpy [[57](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@diamond:2016)]; rule_state_space gives the local state-space models of a fuzzy NARX model; PDCController applies the blended gains around a set point. 

Example 15.2: PDC for the two-tank process

A locally identified model of the two-tank process (fig. [14.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/14-adaptive-grey-box-predictive-control.html#x20-258002r2); five rules on the level of the lower tank, second-order local models) is analyzed and a PDC controller is designed with the decay rate α=0.8:

```
ss = rule_state_space(model)  # (F_i, G_i, H, f_i) per rule
F_list = [s[0] for s in ss]
G_list = [s[1] for s in ss]
# rules that the identification data never activated carry no
# information: they are left out of the LMIs
Phi = np.column_stack([y[1:-1], y[:-2], u[1:-1]])
w = model.model_.firing_strengths(Phi, normalize=True)
support = (w > 0.05).sum(axis=0)
active = np.flatnonzero(support > 0)
print("samples per rule:", support.tolist())
P_open = common_lyapunov([F_list[i] for i in active])
print("open-loop quadratic stability:", P_open is not None)
# PDC gains with the decay rate 0.8, checked a posteriori
Ka, P, info = pdc_gains(
    [F_list[i] for i in active],
    [G_list[i] for i in active],
    decay=0.8,
    return_info=True,
)
print("certificate:", info["ok"], f"worst eig {info[’worst’]:.2e}")
# an inactive rule borrows the gain of its nearest active neighbour
K = np.array([Ka[np.argmin(np.abs(active - i))] for i in range(len(ss))])
print("PDC gains:\n", np.round(K[:, 0, :], 3))
rho = lambda M: np.max(np.abs(np.linalg.eigvals(M)))
radii = [rho(F_list[i] - G_list[i] @ K[i]) for i in active]
print("spectral radius of the local closed loops:", np.round(radii, 3))

```

The identification data cover the levels between about 14 and 41 %. The fifth rule, centered at 60 %, has positive membership only above 46 % and therefore no data at all (samples per rule: 48, 650, 827, 216, 0); its parameters are an artifact of the estimator, and it is left out of the analysis. For the four remaining rules the LMI search finds a common quadratic Lyapunov function of the open-loop models (found: yes): the process is stable in this region, but slow. The PDC gains make it faster; the certificate holds (largest eigenvalue −8.263×10−9 against the tolerance 1×10−8; condition number of P: 90), and the spectral radii of the local closed loops lie between 0.7881 and 0.7970 (fig. [15.4]). The inactive rule borrows the gain of its neighbor; the guarantee holds as long as the level stays where the fifth rule is inactive. In closed loop the PDC controller regulates the level to the set points (ISE 3740, sample sum), but a fuzzy MPC with the same model, which handles the input bounds explicitly, is much better (730.9, fig. [15.3]). The two numbers say different things. The LMI certifies the stability of the homogeneous model; the affine terms of the rules, the input saturation and the plant–model mismatch are outside the certificate and are checked by the simulation. The predictive controller delivers the performance.

!

Figure 15.3. The PDC controller designed by LMIs and the fuzzy MPC with the same fuzzy model on the two-tank process.

!

Figure 15.4. Poles of the local models in open loop (crosses) and under PDC (circles), inside the circle of the decay rate.

In a nutshell: Lyapunov stability and PDC

- Stable local models do not make a stable fuzzy model; blends and switching can destabilize.
- A common quadratic Lyapunov function of the local models proves stability for every weighting; finding it is an LMI problem.
- PDC blends local state-feedback gains with the model’s weights; gains with a guaranteed decay rate solve LMIs after a change of variables and a Schur complement.
- The ARX realization with measured states makes PDC applicable to fuzzy NARX models; saturation and offsets are outside the guarantee.

### Questions

1.
Why can a TS model with only stable local models be unstable?

2.
Why is the common Lyapunov condition only sufficient? What does it mean that it failed in the example?

3.
Which properties of the closed loop does the PDC design guarantee, and which does it not?
