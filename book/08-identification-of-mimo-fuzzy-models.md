# 8 Identification of MIMO fuzzy models

> Multivariable processes add interaction and directionality to nonlinearity. This chapter identifies a MIMO Takagi–Sugeno model of a high-purity distillation column, the most demanding case study of the book.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html

## Chapter 8
Identification of MIMO fuzzy models

Multivariable processes add interaction and directionality to nonlinearity. This chapter identifies a MIMO Takagi–Sugeno model of a high-purity distillation column, the most demanding case study of the book. It first explains what directionality means for identification and why data from ordinary experiments are not informative enough. It then shows how the experiment is designed for the purpose, how the rule base is chosen from knowledge about the nonlinearity, and how the local MIMO ARX models are estimated by local least squares and checked for stability. The example validates the model and analyzes its local gain matrices. The model is used by the multivariable predictive controller of Chapter [12](https://complexsystemsintelligence.github.io/fuzzymbc/book/12-multivariable-fuzzy-predictive-control.html#x18-23300012).

### 8.1 Interaction and directionality

The column. A binary distillation column (fig. [8.1], Appendix [A.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-274000A.3)) separates a feed into a light top product, the distillate, and a heavy bottom product. In the LV configuration two flows are manipulated: the reflux L, liquid returned from the condenser to the top, and the boilup V, vapor generated in the reboiler. The controlled outputs are the impurities of the two products, y1=1−xD at the top and y2=xB at the bottom. Every input moves both outputs: more reflux makes the top purer but also pushes light component down to the bottom. The process is a 2×2 multivariable system with strong interaction, and it is strongly nonlinear, because its gains change by orders of magnitude with the purity of the products.

![Figure 8.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web53x.svg)

Figure 8.1. The distillation column in LV configuration: refluxLand boilupVare the inputs, the top and bottom impurities the outputs; feed flow and composition are disturbances.

Directionality. The steady-state gain matrix K of a multivariable process maps input changes to output changes, Δys=KΔu. Its singular value decomposition, K=∑ ⁡iσiwiviT, finds the input directions vi that the process amplifies most and least; the singular values σ1≥σ2 are the gains in these directions, and their ratio, the condition number, measures how differently the process responds to differently directed moves. For the column, moving reflux and boilup in the same direction changes the internal flows but hardly the separation, so the purities change little: this is the low-gain direction. Moving them in opposite directions changes the split between the products and the purities a lot: the high-gain direction (fig. [8.2]). Example [3.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-84003r6) found a condition number above one hundred for the linear model of the column.

![Figure 8.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web54x.svg)

Figure 8.2. Directionality of a high-purity distillation column. Moving refluxLand boilupVtogether changes the purities little (low gain); moving them in opposite directions changes them a lot (high gain). A model must be identified from data that excite both directions.

Why directionality is an identification problem. In an open-loop experiment both inputs are moved independently, and the outputs respond mostly to the high-gain component of the moves; the low-gain component disappears in the noise. The data then determine the high-gain behavior well and the low-gain behavior poorly, and a model identified from them may even get the sign of the small singular value wrong. A controller, however, needs exactly the low-gain behavior: to make both products purer at the same time it must move the inputs in the low-gain direction, and an error there turns into large, wrong input moves [[17](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@skogestad:1997)]. In the language of Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004), the matrix ΦTΦ is nearly singular in the low-gain direction, and the estimate is uncertain exactly where precision matters.

### 8.2 Designing the experiment

The remedy is to excite the low-gain direction deliberately. A closed-loop experiment does this naturally: two simple controllers keep both impurities near their set points, and the set points change randomly and independently. To change both impurities in the same direction, the controllers must move the inputs in the low-gain direction, with large moves because the gain is small, so this direction is excited as strongly as the other. Feedback correlates the inputs with past noise, which biases some estimators, but with the high signal-to-noise ratio of composition measurements and the large set-point changes the effect is small [[14](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@ljung:1999)]. The identification data of the first edition, 10 000 samples at a sampling time of 2 min from Skogestad’s column A, were produced this way; they are distributed with fuzzymbc.

### 8.3 A MIMO TS model with shared rules

The rule base. The rules are defined on the variables that change the gains, the top and bottom impurities themselves, with four triangular sets on each (cores 0.0025, 0.005, 0.01, 0.0125). The 16 rules are

Ri1i2:IF y1(k−1) is A1,i1 AND y2(k−1) is A2,i2 THEN y(k)= ∑j=1naAi1i2,jy(k−j)+ ∑j=1nbBi1i2,ju(k−j)+ci1i2,q:mimo−rules(8.1)

with inputs u=[L,V]T. Each rule carries a complete local MIMO ARX model ([3.15](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-84001r15)), with its own gains, interactions and directionality. Both outputs share the antecedents: the operating regime is a property of the column, not of one product.

Local estimation. The consequents are estimated by local weighted least squares ([4.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-118002r9)). With the regressor φ(k)=[y(k−1)T,…,u(k−1)T,…,1]T the problem decouples per rule and per output: row o of the local model of rule i is

| 𝜃^i,o=(ΦTWiΦ)−1ΦTWiyo, | (8.2) |
|---|---|

so the 16 rules and two outputs give 32 small regressions with the same weighted regression matrix per rule. Local estimation keeps the rules interpretable as local linearizations, which the LPV-type predictive controller of Chapter [12](https://complexsystemsintelligence.github.io/fuzzymbc/book/12-multivariable-fuzzy-predictive-control.html#x18-23300012) needs: it uses the local models, blended at the current operating point, as the linear model of the plant.

Local stability. A local MIMO ARX model is stable if all eigenvalues of its companion matrix,

| Fi=[Ai,1Ai,2⋯Ai,naI0⋯0⋱⋮], | (8.3) |
|---|---|

lie inside the unit circle (rule_poles). Rules whose regions the data hardly visit may come out unstable; they do no harm where the process operates, but they must be watched, or stabilized by the constraints of Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004). The local static gain matrix Ki=(I−∑ ⁡jAi,j)−1 ∑jBi,j of every stable rule shows how the gains and the directionality change over the operating range.

Reproducing the first edition. The file of the first edition stores y(k+1) and u(k) in the same row; with this alignment and without regularization the local estimates of fuzzymbc reproduce the coefficients of the MATLAB model of the first edition: the largest absolute differences are 1.2×10−4 in the autoregressive matrices, 9.4×10−7 in the input matrices and 3.4×10−7 in the offsets, and the test suite checks them with the tolerances 2×10−4 (absolute) and 10−3 (relative). The example below uses the default ridge term 10−9, which changes the coefficients slightly (largest difference 0.08 in A). 

Example 8.1: A MIMO model of the distillation column (first edition, Example 4.3)

Local models of first and second order are identified from the closed-loop data and validated in free run on new data that excite both gain directions:

```
cores = [0.0025, 0.005, 0.01, 0.0125]
parts = [Partition.ruspini(cores, name=f"y{o}(k-1)") for o in (1, 2)]
ts = TSModel(
    RuleAntecedent(parts), antecedent_features=[0, 1], estimation="local"
)
names = dict(output_names=["y1", "y2"], input_names=["L", "V"])
models = {}
for order in (2, 1):
    m = FuzzyNARX(ts, na=order, nb=order, nk=1, **names)
    models[order] = m.fit(data.u, data.y)
    r2 = m.score(data.u[:2000], data.y[:2000], mode="prediction")
    n_unstable = int((~rule_poles(m)["stable"]).sum())
    print(
        f"na = nb = {order}: one-step R2 = {r2:.6f}, "
        f"unstable local models: {n_unstable} of 16"
    )
model = models[2]

```

The second-order local models (na=nb=2) of the first edition predict best (free-run RMSE 1.674×10−4 and 2.552×10−4 for the two impurities; first-order local models: 5.069×10−4 and 5.228×10−4, fig. [8.3]). The local stability analysis finds 3 unstable local models among the 16 second-order ones: rules at the corners of the grid that the closed-loop experiment hardly visits (fig. [8.4]).

!

Figure 8.3. The MIMO TS model predicts both impurities in free run under input moves in both gain directions.

!

Figure 8.4. The closed-loop experiment covers the region of the inner rules; the corners of the grid see few data.

The local gain matrices of the stable rules show the directionality across the operating range:

```
# static gain matrix of every local model: K = (I - A1 - A2)^-1 (B1 + B2)
stable = rule_poles(model)["stable"].to_numpy()
cond = 
for i, C in enumerate(model.model_.coef_):
    A = C[:, 0:2] + C[:, 2:4]  # y1, y2 at k-1 and k-2
    B = C[:, 4:6] + C[:, 6:8]  # L, V at k-1 and k-2
    K = np.linalg.solve(np.eye(2) - A, B)
    sv = np.linalg.svd(K, compute_uv=False)
    if stable[i]:
        cond.append((i, sv[0], sv[1], sv[0] / sv[1]))
        print(
            f"rule {i:2d}: singular values {sv[0]:.2e}, {sv[1]:.2e}, "
            f"condition {sv[0] / sv[1]:6.1f}"
        )

```

The condition numbers range from 70.34 to 657.2, and the small singular value, the gain in the low-gain direction, from 2.754×10−3 to 0.02076. The column is ill-conditioned everywhere, and how much differs from regime to regime; a single linear model cannot capture this, the fuzzy model can.

Skogestad’s tutorial [[17](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@skogestad:1997)] explains the dynamics and directionality of distillation columns; the column model of Appendix [A.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-274000A.3) is his column A. MIMO TS models identified by fuzzy clustering are treated in [[25](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2007:cluster)].

In a nutshell: MIMO identification

- Interaction and directionality: the singular values of the gain matrix are the gains in the most and least amplified input directions; their ratio is the condition number.
- Open-loop data determine the low-gain direction poorly; a closed-loop experiment with random set points excites it.
- Schedule the rules on the variables that change the gains, share them among the outputs, and estimate the local MIMO ARX models by local least squares.
- Check the local poles and gain matrices; rules without data may be unstable.

### Questions

1.
Why do the impurities, and not the reflux and the boilup, schedule the rules of the column model?

2.
Why does a closed-loop experiment with changing set points excite the low-gain direction?

3.
Show that local least squares for a MIMO model decouples per output. Does global least squares decouple too?

4.
What would you do with the unstable local models at the corners of the grid if the controller had to operate there?
