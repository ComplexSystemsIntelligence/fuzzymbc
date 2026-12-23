# 9 Evolving and gradient-trained Takagi–Sugeno models

> The identification methods of the previous chapters work in batch: the data are collected, the model is built, and it stays as it is. Two lines of research that matured after the first edition relax this.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html

## Chapter 9
Evolving and gradient-trained Takagi–Sugeno models

The identification methods of the previous chapters work in batch: the data are collected, the model is built, and it stays as it is. Two lines of research that matured after the first edition relax this. Evolving Takagi–Sugeno models grow and change their rule base while data arrive and so follow a process that drifts into new operating regions; gradient-trained TSK models optimize all their parameters, the fuzzy sets included, the way neural networks are trained. The chapter first explains when each is needed, then presents one representative of each, the eTS algorithm and the MBGD-RDA training method, with their equations, and finally discusses how their rules may be read and used in control. Both are implemented in fuzzymbc with the same interface as the other models.

### 9.1 Models that learn while the process runs

Processes change: catalysts age, heat exchangers foul, the product mix changes, a unit is operated in a range it never saw during identification. A model identified once must then be adapted. If the process stays within the operating regimes of the rule base and only its parameters drift, updating the consequents by recursive least squares is enough (Section [4.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1200004.5)); Chapter [14](https://complexsystemsintelligence.github.io/fuzzymbc/book/14-adaptive-grey-box-predictive-control.html#x20-25200014) builds a controller on this. If the process moves into regions that no rule covers, however, adapting the consequents is not enough: the fuzzy sets do not reach the new data, and new rules are needed. Evolving fuzzy models create, modify and remove rules on line, from the stream of data, without storing the data and without a batch re-identification.

At the other end stands the case in which plenty of data are available and the model is needed only for prediction, not for interpretation. Then the separation of Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004), antecedents first and consequents by least squares, is not necessary: all parameters can be optimized jointly by gradient descent, as in neural networks (Section [5.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1400005.4)). The difficulty is that gradient training of fuzzy models is easily trapped in poor local minima and overfits; recent methods make it robust.

### 9.2 Evolving Takagi–Sugeno models

The potential of a sample. The eTS algorithm of Angelov and Filev [[42](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@angelov:2004)] decides about the rule base with a density measure. The potential of a sample is high if many past samples lie close to it in the normalized product space ξ=[xTy]T of inputs and output. With a Cauchy-type kernel it is

| Pk(ξk)=11+1k−1∑l=1k−1‖ξk−ξl‖2=k−1(k−1)(𝜗k+1)+σk−2νk, | (9.1) |
|---|---|

with 𝜗k= ‖ξk‖2, σk=∑ ⁡l<k ‖ξl‖2 and νk=ξkT∑ ⁡l<kξl. The second form shows why the method works on a stream: the mean squared distance to all past samples needs only two running sums, σk and ∑ ⁡lξl, which are updated with every sample. The potentials of the existing focal points, the centers of the rules, are updated recursively as well, because the new sample changes their neighborhoods.

Creating and replacing rules. A sample whose potential exceeds the potential of every focal point describes the data better than any existing rule: it becomes a new focal point, unless it lies close to an existing one, which it then replaces. The eTS+ extension [[43](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@angelov:2010)] adds a second criterion: a sample whose potential is lower than that of every focal point and that is far from all rules also starts a new rule. This lets the model follow a drift into a new region before many data have accumulated there; samples of low potential near existing rules are treated as noise. eTS+ also removes rules that have lost their support and adapts the widths of the fuzzy sets; fuzzymbc implements the two creation criteria with fixed widths. Each rule has Gaussian antecedents centered at its focal point (fig. [9.1]).

Updating the consequents. Between changes of the rule base the consequents are updated by fuzzily weighted recursive least squares, one RLS recursion ([4.10](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-120001r10)) per rule with the normalized degree of fulfillment as weight: the local objective ([4.8](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-118001r8)) in recursive form. When a rule is added, its consequent is initialized from the weighted average of the existing ones and its covariance matrix with a large value, so that it learns quickly. The rules therefore remain local models, usable by the LPV-type controllers of Part III.

![Figure 9.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web55x.svg)

Figure 9.1. One step of an evolving TS model: the density (potential) of the new sample decides about the rule base, recursive least squares updates the consequents.

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web56x.svg)

### 9.3 Gradient training of TSK models

The gradients. A first-order TSK model with Gaussian antecedents and product conjunction,

| ŷ=∑i=1cβi(x)yi(x),yi=φeT𝜃i,βi=wi∑jwj,wi=∏je−(xj−vi,j)2∕(2σi,j2), | (9.2) |
|---|---|

is differentiable in all its parameters. By the chain rule, with ∂βi∕∂wi taken into account through the normalization,

| ∂ŷ∂𝜃i=βiφe,∂ŷ∂vi,j=(yi−ŷ)βixj−vi,jσi,j2,∂ŷ∂σi,j=(yi−ŷ)βi(xj−vi,j)2σi,j3. | (9.3) |
|---|---|

The factor yi−ŷ has a clear meaning: a center moves only if its rule’s prediction differs from the model’s, and it moves towards the data where the rule would improve the model.

Making it robust. Plain gradient descent on all parameters converges slowly, gets stuck in local minima and overfits. Wu, Yuan, Huang and Tan [[44](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@wu:2020)] made the training of TSK models reliable with three ingredients, hence the name MBGD-RDA (mini-batch gradient descent with regularization, DropRule and AdaBound):

- ℓ2regularization of the consequent slopes, which keeps the local models from growing large where few data lie;
- DropRule: in every mini-batch each rule is switched off with a given probability, so that the rules cannot rely on each other and each must be useful on its own, the fuzzy counterpart of dropout in neural networks;
- the AdaBound optimizer, which starts like Adam, with step sizes adapted to each parameter, and bounds the step sizes so that they converge to those of plain gradient descent, which generalizes better.

fuzzymbc implements the analytic gradients ([9.3]) in NumPy, so no deep-learning framework is needed.

Interpretation. The rules are trained for the prediction of the whole model, so they cooperate like the rules of a globally estimated model (Section [4.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1150004.4)): they are basis functions, not local linearizations, and fuzzymbc marks such models with interpretation_ = "global". A controller must then use the Taylor linearization of the model, not the consequents of the active rules.

### 9.4 Which method when

The methods of this chapter complement those of Chapters [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)–[5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005) rather than replace them (table [9.1]).

Table 9.1. Batch, evolving and gradient-trained identification compared.

|  | batch (clustering, LS, QP) | evolving (eTS) | gradient (MBGD-RDA) |
|---|---|---|---|
| data | stored record | stream, not stored | large stored record |
| rule base | fixed after identification | grows and changes | fixed number, tuned |
| prior knowledge | constraints on consequents | hardly | hardly |
| interpretation | local (or global) | local | global |
| typical use | model-based control | drifting processes, monitoring | accurate prediction |
|  |

In fuzzymbc.EvolvingTS(radius, input_range) learns sample by sample with partial_fit(x, y); GradientTSK(n_rules, epochs, batch_size, learning_rate, l2, drop_rule) trains in batch. Both are TS models with linearization and inversion. 

Example 9.1: Following a drift with eTS

The two-tank process first operates in a low region and then in a high one. A batch TS model is identified in the first half; eTS learns from the stream, predicting every sample before it learns from it:

```
# normalization ranges (known instrument ranges)
lo = np.r_[Phi.min(0), target.min()]
hi = np.r_[Phi.max(0), target.max()]
ets = EvolvingTS(radius=0.8, input_range=(lo, hi))
pred = np.zeros(len(target))
for k, (phi, t) in enumerate(zip(Phi, target)):
    # predict first, then learn from the new sample
    pred[k] = ets.predict(phi[None])[0] if k > 0 else t
    ets.partial_fit(phi, t)
print("rules after the stream:", ets.n_rules_)

```

The batch model extrapolates badly in the second half (one-step RMSE 0.2482), while eTS adds rules when the new region appears and keeps the error small (0.01454, with 6 rules at the end, fig. [9.2]).

!

Figure 9.2. eTS predicts the level one step ahead throughout; the batch model trained on the first half fails after the change of operating region; the rule base grows when new data arrive.



Example 9.2: A gradient-trained TSK model of the pH process

Six rules trained by MBGD-RDA are compared with six rules from modified Gath–Geva clustering (example [5.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-144032r3)) and with the 24-rule zero-order grid, all as NARX models of the pH process in free run on validation data:

```
# mini-batch gradients with L2 regularization, DropRule and AdaBound
training = dict(epochs=200, batch_size=64, learning_rate=0.02)
robust = dict(l2=1e-3, drop_rule=0.25, random_state=0)
models = {
    "MBGD-RDA, 6 rules": Scaled(GradientTSK(n_rules=6, **training, **robust)),
    "modified GG, 6 rules": TSModel(
        antecedent="mgg", n_rules=6, random_state=0
    ),
    "grid 4 x 6, zero order": TSModel(n_sets=[4, 6], order=0),
}
res = {}
for name, est in models.items():
    narx = FuzzyNARX(est, na=1, nb=1).fit(u_id, y_id)
    ys = narx.simulate(u_val, y_val[:1], clip=True)
    res[name] = (ys, float(np.sqrt(np.mean((ys - y_val) ** 2))), narx)
    print(f"{name:24s} free-run RMSE {res[name][1]:.3f}")

```

The gradient-trained model reaches a free-run RMSE of 0.2260, comparable to the clustering-based model (0.1960) and far better than the grid (0.7048, fig. [9.3]). Unlike clustering, gradient training depends on the random initialization and on the order of the mini-batches: over five seeds the free-run RMSE is 0.2070±0.03358 (range 0.1609 to 0.2389), so a single run should be read with this spread in mind. Clustering is cheaper and gives local models; gradient training needs no clustering engine and scales to large data sets.

!

Figure 9.3. Training curve of MBGD-RDA (a) and free-run validation of three pH models (b).

Further evolving methods, such as FLEXFIS [[45](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@lughofer:2008)], differ mainly in how they decide about new rules and how they adapt the antecedents.

In a nutshell: Evolving and gradient-trained models

- eTS: the potential, a recursively computed density, decides about new and replaced rules; weighted RLS updates the local consequents; the model follows drifts into new regions.
- MBGD-RDA: all parameters by mini-batch gradients, made robust by ℓ2 regularization, DropRule and AdaBound; the rules are globally interpreted.
- Batch identification remains the choice when prior knowledge and interpretable local models matter.

### Questions

1.
Show that the two forms of the potential ([9.1]) are equal, and explain why the second can be computed on a stream.

2.
When does eTS create a new rule, and why does eTS+ also create rules from samples of low potential?

3.
Why are the rules of a gradient-trained TSK model globally interpreted?

4.
Which of the two models would you use in an adaptive predictive controller, and with which linearization?
