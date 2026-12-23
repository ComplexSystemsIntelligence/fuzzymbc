# 5 Antecedents: partitions, clusters and model structure

> Chapter 4 estimated the consequents of a fuzzy model whose rules were given. This chapter asks where the rules come from.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html

## Chapter 5
Antecedents: partitions, clusters and model structure

Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) estimated the consequents of a fuzzy model whose rules were given. This chapter asks where the rules come from. It first states what the antecedents decide and why a regular grid of fuzzy sets is rarely the best answer for dynamic processes. It then treats fuzzy clustering in detail, because clustering is the most important tool for placing rules where the data are: fuzzy c-means, the Gustafson–Kessel algorithm with its adaptive distance norm, the Gath–Geva algorithm and its modified version for identification. It shows how a cluster in the product space of regressors and output becomes a fuzzy rule, how the projections of the clusters become fuzzy sets, and how the clusters describe operating regimes. The same models are then read as radial basis function and local model networks. The chapter closes with the choice of the structure: the number of rules, the model orders and the regressors, and the constraints that keep tuned fuzzy sets meaningful. The presentation follows the book on fuzzy clustering by Abonyi and Feil [[25](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2007:cluster)], where the algorithms are developed further; the overlap is intentional, so that this chapter can be read alone.

### 5.1 What the antecedents decide

The antecedents of a Takagi–Sugeno model define its operating regimes: the regions of the scheduling space in which one local model is valid, and the smooth transitions between them. Three decisions have to be made: which variables span the scheduling space (Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003)), how many regimes there are, and where they lie and how wide they are. Once they are fixed, the consequents follow by least squares; but if they are badly chosen, no consequent estimation can repair the model.

Grid partitions. The simplest antecedent structure is a grid: every scheduling variable is partitioned into a few fuzzy sets, preferably a Ruspini partition with linguistic labels (“low”, “medium”, “high”), and every combination of sets is a rule. Grid partitions are transparent, easy to build from expert knowledge, and the meaning of every set is clear. Their weakness is the number of rules: with p sets on each of n variables there are pn rules, and for a dynamic process most of them see no data. The regressor of a dynamic model, [y(k−1),…,u(k−1),…], does not fill its space: the past outputs follow from the past inputs, so the data lie on a thin manifold, and a grid spends most of its rules where the process never goes (fig. [5.1]a). Grid partitions are therefore the right choice for one or two scheduling variables with known operating ranges, for example a level or a flow rate, and for models built from knowledge.

Scattered partitions. The alternative is to let every rule have its own region, placed where the data are and shaped by the local behavior of the process (fig. [5.1]b). The regions are found by fuzzy clustering. The rules are then fewer and each is supported by data, but their fuzzy sets are no longer shared by several rules, and linguistic labels must be found afterwards, if at all. Between the two extremes lie tree-structured partitions, which split the scheduling space recursively where the model error is largest (the LOLIMOT algorithm [[13](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@nelles:2020)]), and the Delaunay partitions of Chapter [6](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1500006).

![Figure 5.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web40x.svg)

Figure 5.1. The data of a dynamic process occupy a small part of the regressor space (red curve). A grid partition (a) spends most rules where there are no data; clustering (b) places a few rules along the data.

### 5.2 Fuzzy clustering

Clustering partitions a set of data into groups whose members are similar to each other and different from the members of other groups. In fuzzy clustering a sample may belong to several clusters with degrees between zero and one [[26](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@bezdek:1981)]. This is exactly what a fuzzy model needs: a sample in the transition between two operating regimes belongs partly to both.

#### The data and the partition

Let the data be N vectors zk∈ℝn, k=1,…,N; for identification they will be the product-space vectors zk=[φ(k)Ty(k)]T. A fuzzy partition into c clusters is a matrix U=[μi,k] of membership degrees with

| μi,k∈[0,1],∑i=1cμi,k=1for every k,0<∑k=1Nμi,k<Nfor every i: | (5.1) |
|---|---|

every sample distributes a total membership of one among the clusters, and no cluster is empty or contains everything. The first condition is the same as the Ruspini condition of the normalized degrees of fulfillment of a TS model.

#### Fuzzy c-means

The fuzzy c-means (FCM) algorithm [[26](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@bezdek:1981)] represents every cluster by a prototype, its center vi, and minimizes the weighted sum of squared distances of the samples from the centers,

| J(U,V)=∑i=1c∑k=1Nμi,kmDi,k2,Di,k2=‖zk−vi‖A2=(zk−vi)TA(zk−vi), | (5.2) |
|---|---|

subject to ([5.1]). The fuzziness exponentm>1 controls how strongly the memberships overlap: m→1 gives a crisp partition, large m gives equal memberships everywhere; m=2 is the common choice. The norm-inducing matrix A is the identity for the Euclidean distance. The minimum cannot be found in closed form, but each of the two sets of unknowns has an explicit optimum when the other is fixed. With the memberships fixed, the centers are the weighted means of the data; with the centers fixed, the memberships follow from the Lagrange conditions of the constrained problem:

| vi=∑k=1Nμi,kmzk∑k=1Nμi,km,μi,k=1∑j=1c(Di,k∕Dj,k)2∕(m−1). | (5.3) |
|---|---|

FCM alternates the two updates until the partition stops changing (algorithm [5.1]). Every step decreases the objective, so the iteration converges, although to a local minimum that may depend on the initial partition; running it from several random starts and keeping the best result is common practice. The membership update has a simple meaning: a sample belongs to a cluster in inverse proportion to its distance, relative to its distances from the other clusters.

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web41x.svg)

FCM with the Euclidean distance finds round clusters of similar size. The data of a nonlinear function, however, are not round clouds: they are pieces of a curve or a surface. FCM can still cover them with prototypes along the curve, but its clusters say nothing about the shape of the data around their centers.

#### Gustafson–Kessel: clusters that adapt their shape

The Gustafson–Kessel (GK) algorithm [[27](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@gustafson:1979)] gives every cluster its own norm-inducing matrix Ai, so that every cluster can take the shape of an ellipsoid of any orientation. The matrices are optimized together with the centers and the memberships. To prevent the trivial solution Ai=0, the volume of each cluster is fixed, det ⁡Ai=ρi. The optimal matrix is then built from the fuzzy covariance matrix of the cluster,

| Fi=∑k=1Nμi,km(zk−vi)(zk−vi)T∑k=1Nμi,km,Ai=(ρidet⁡Fi)1∕nFi−1. | (5.4) |
|---|---|

The distance Di,k2=(zk−vi)TAi(zk−vi) is a Mahalanobis-type distance: it is short along the directions in which the cluster is long, and long across them. The algorithm is FCM with one more step in every iteration, the computation of Fi and Ai before the distances.

The eigenvectors and eigenvalues of Fi describe the cluster. The eigenvectors are the axes of the ellipsoid, the square roots of the eigenvalues its extensions along them. If the data of a cluster lie close to a hyperplane, the smallest eigenvalue is much smaller than the others, and its eigenvector is the normal vector of that hyperplane. This is the property that makes GK clustering an identification method: a flat cluster in the product space of regressors and output is a local linear model.

#### Gath–Geva: clusters of different size and density

GK clusters all have the same volume. The Gath–Geva (GG) algorithm [[28](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@gath:1989)] removes this restriction by treating the data as samples of a mixture of Gaussian distributions. The distance is inversely proportional to the probability that the sample was generated by the cluster,

| Di,k2=det⁡Fiαiexp⁡(12(zk−vi)TFi−1(zk−vi)),αi=1N∑k=1Nμi,k, | (5.5) |
|---|---|

where αi is the prior probability of the cluster (in the Gath–Geva algorithm the covariance is computed with m=1 weights). Because the distance grows exponentially, GG clusters are sharper than GK clusters and can have very different sizes and densities, which suits processes that spend most of their time in a few operating points and pass quickly through others. The price is a stronger dependence on the initialization; GG is usually started from an FCM or GK partition.

### 5.3 From clusters to rules

#### Clustering in the product space

A first-order TS model approximates the nonlinear surface y=f(φ) by local hyperplanes. Clustering the data in the product spacez=[φTy]T with GK or GG clusters finds the regions in which the surface is approximately flat: the center of a cluster tells where the rule is, the orientation of the cluster tells the local hyperplane, and the memberships tell how far the rule is valid (fig. [5.2]).

![Figure 5.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web42x.svg)

Figure 5.2. Product-space clustering. Flat, elongated clusters in the space of scheduling variable and output follow the locally linear pieces of the data; their projections onto the scheduling variable give the antecedent sets, narrow where the function bends fast.

The consequents from the clusters. Partition the center and the covariance of cluster i according to z=[φTy]T and let ei=[ei,ϕTei,y]T be the eigenvector of the smallest eigenvalue of Fi. The hyperplane through the center with this normal, eiT(z−vi)=0, solved for y gives the local model

| y=aiTφ+bi,ai=−ei,ϕei,y,bi=−eiTviei,y. | (5.6) |
|---|---|

This estimate is a total least-squares fit of the cluster’s data, which treats errors in all coordinates alike. In practice the consequents are usually re-estimated by the local weighted least squares of Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004), with the cluster memberships as weights, which gives almost the same local models for flat clusters and allows prior knowledge as constraints.

The antecedents from the clusters. The clusters are ellipsoids in the product space, but a rule needs fuzzy sets on the scheduling variables. They are obtained by projection: the memberships μi,k are projected onto each scheduling variable zj, and a parametric membership function, usually a Gaussian, is fitted to the projected values,

| Ai,j(zj)=exp⁡(−(zj−vi,j)22σi,j2),σi,j2=∑kμi,km(zj,k−vi,j)2∑kμi,km. | (5.7) |
|---|---|

The rule is then the conjunction of the projected sets. The projection loses information: an oblique ellipsoid is replaced by the axis-parallel box of its shadows, so the rule fires also where the cluster has no data, and the model differs from the clustering result. This is the decomposition error.

The modified Gath–Geva algorithm. Abonyi, Babuška and Szeifert [[29](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2002:mgg)] avoid the decomposition error by building the identification goal into the clustering. Each cluster is described by an axis-parallel Gaussian in the space of the scheduling variables, which is a product of one-dimensional Gaussian fuzzy sets, together with a local linear model of the output and the variance of its error. The distance of a sample from a cluster combines the distance in the scheduling space with the prediction error of the local model, and the clustering is a constrained Gaussian mixture of regression models. The antecedent sets are the clusters themselves, the rule weights are the cluster priors, and the consequents come out of the clustering. fuzzyclust [[2](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@fuzzyclust)] implements all engines, and TSModel uses them with the option antecedent set to "mgg", "gg" or "gk" (algorithm [5.2]).

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web43x.svg)

Example 5.1: From fuzzy clusters to fuzzy rules

The function y=2tanh ⁡x+0.3x of example [4.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-119001r2) is sampled with noise and clustered in the product space [x,y] into four clusters. First, fuzzy c-means is written out from ([5.3]):

```
# random fuzzy partition: every row sums to one
U = rng.dirichlet(np.ones(c), size=len(Z))
for it in range(100):
    W = U**m
    # cluster centers: weighted means of the data
    V = (W.T @ Z) / W.sum(axis=0)[:, None]
    # squared distances of every sample from every center
    D2 = ((Z[:, None, :] - V[None, :, :]) ** 2).sum(axis=2) + 1e-12
    # memberships: inverse relative distances
    R = D2 ** (-1 / (m - 1))
    U_new = R / R.sum(axis=1, keepdims=True)
    if np.max(np.abs(U_new - U)) < 1e-6:
        break
    U = U_new
print(f"FCM: {it} iterations; centers:")
print(np.round(V[np.argsort(V[:, 0])], 2))

```

It converges in 55 iterations, with centers along the curve and round clusters that do not reflect its slope (fig. [5.3]a). The Gustafson–Kessel algorithm of fuzzyclust finds flat clusters; from each, the local line ([5.6]) and the projected Gaussian set ([5.7]) are computed:

```
gk = GK(n_clusters=c, m=m, random_state=0, n_init=3).fit(Z)
order = np.argsort(gk.cluster_centers_[:, 0])
rules = 
for i in order:
    v, F = gk.cluster_centers_[i], gk.covariances_[i]
    # eigenvalues in ascending order: E[:, 0] is the normal
    lam, E = np.linalg.eigh(F)
    normal = E[:, 0]
    # local line through the center: y = slope * x + offset
    slope = -normal[0] / normal[1]
    offset = v[1] - slope * v[0]
    # Gaussian set from the projection of the cluster onto x
    u = gk.membership_[:, i] ** m
    sigma = np.sqrt(np.sum(u * (x - v[0]) ** 2) / np.sum(u))
    rules.append((v[0], sigma, slope, offset))
    print(
        f"IF x is about {v[0]:5.2f} (sigma {sigma:.2f}) "
        f"THEN y = {slope:.2f} x + {offset:5.2f}"
    )

```

The four rules read, for example, “IF x is about −0.5642 THEN y=1.804x+…”; the slopes of the rules, 0.4291, 1.804, 1.728 and 0.4492, are close to the tangents of the function at the cluster centers, 0.3979, 1.778, 1.884 and 0.3961 (fig. [5.3]b): the clusters are local linearizations. With the normalized degrees of fulfillment the rules form a TS model,

```
def ts_from_clusters(xq):
    mu = np.array(
        [np.exp(-0.5 * ((xq - cx) / s) ** 2) for cx, s, _, _ in rules]
    ).T
    beta = mu / mu.sum(axis=1, keepdims=True)  # normalized degrees
    local = np.array([a * xq + b for _, _, a, b in rules]).T
    return (beta * local).sum(axis=1)


pkg = TSModel(antecedent="gk", n_rules=c, estimation="local", random_state=0)
pkg.fit(x[:, None], y)
grid = np.linspace(-3, 3, 301)
for name, yy in (
    ("clusters as rules", ts_from_clusters(grid)),
    ("TSModel(antecedent=’gk’)", pkg.predict(grid[:, None])),
):
    print(f"{name:26s} RMSE = {np.sqrt(np.mean((yy - f(grid)) ** 2)):.4f}")

```

whose error is 0.06809; the model that TSModel builds from the same clustering with locally re-estimated consequents has the error 0.06767. Four rules found by clustering do the work of a grid of four sets with consequents estimated by least squares, and they are interpretable at once.

!

Figure 5.3. From clusters to rules. (a) Fuzzy c-means places round clusters along the data (colors: the cluster of largest membership; crosses: centers). (b) Gustafson–Kessel clusters (ellipses) are flat; the eigenvector of their smallest eigenvalue gives the local lines (dashed). (c) The projections of the clusters are the antecedent fuzzy sets.

### 5.4 Operating regimes and network interpretations

Operating regimes. A cluster in the scheduling space is an operating regime: a region of operating conditions in which the process behaves approximately like one linear system. The multiple-model view of control engineering [[12](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@johansen:2000), [30](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@murraysmith:1997)] describes a nonlinear process as a set of such regimes with a local model in each and smooth validity functions between them; a TS model is exactly such a description, with the normalized degrees of fulfillment as validity functions. Clustering thus finds operating regimes from data, without the engineer having to define them. Applied to historical process data along the time axis, the same idea segments a record into periods of homogeneous behavior; the modified Gath–Geva algorithm has been used this way for the segmentation of multivariate time series [[31](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2005:segmentation)].

Radial basis function networks. Consider a zero-order TS model with Gaussian membership functions and the product as conjunction. The degree of fulfillment of rule i is

| wi(z)=∏j=1nexp⁡(−(zj−vi,j)22σi,j2)=exp⁡(−12(z−vi)TΣi−1(z−vi)), | (5.8) |
|---|---|

with Σi= diag ⁡(σi,12,… ⁡,σi,n2): a Gaussian radial basis function with center vi, and the output is

| ŷ(z)=∑i=1cwi(z)bi∑i=1cwi(z). | (5.9) |
|---|---|

This is a normalized radial basis function network [[32](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@moody:1989)]: a hidden layer of Gaussian units, normalized, and a linear output layer whose weights are the consequent constants (fig. [5.4]). Jang and Sun [[33](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@jang:1993:rbf)] showed this functional equivalence; Hunt, Haas and Murray-Smith [[34](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@hunt:1996)] extended it to first-order models, in which the output weights are replaced by local linear models,

| ŷ(z,φ)=∑i=1cβi(z)(aiTφ+bi),βi(z)=wi(z)∑jwj(z): | (5.10) |
|---|---|

a local model network, the structure on which the LOLIMOT algorithm is built [[13](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@nelles:2020)].

![Figure 5.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web44x.svg)

Figure 5.4. A Takagi–Sugeno model with Gaussian sets and product conjunction drawn as a network. The degrees of fulfillment are Gaussian basis functions; after normalization they weight constants (normalized RBF network) or local linear models (local model network).

The equivalence is useful in both directions. Training methods of neural networks, such as placing the centers by clustering and the output weights by least squares [[32](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@moody:1989)], or refining all parameters by gradient descent, apply to fuzzy models (Chapter [9](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1860009)). Conversely, a network whose units have been placed by clustering can be read as rules, provided the units are few and well separated, and the output layer was estimated locally (Section [4.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1150004.4)). A network trained only for accuracy is a set of basis functions, not a rule base: interpretability is a property of how the model is built, not of the formula.

### 5.5 The structure of the model

#### The number of rules

The number of clusters is the number of rules, and it has to be chosen. Two kinds of evidence are available. Cluster validity indices judge the partition itself. The partition coefficient

| PC=1N∑k=1N∑i=1cμi,k2 | (5.11) |
|---|---|

is one for a crisp partition and 1∕c for completely overlapping clusters; the Xie–Beni index [[35](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@xie:1991)]

| XB=∑i∑kμi,km‖zk−vi‖2Nmin⁡i≠j‖vi−vj‖2 | (5.12) |
|---|---|

is small for compact clusters far from each other. Validity indices measure how well the data are grouped. For identification, however, the question is how well the rules explain the output, which the model error on validation data answers directly. The two need not agree: a smooth nonlinearity has no natural clusters, and the right number of rules is the smallest one with which the model error reaches the noise level. Many further indices and the stability-based choice of the number of clusters are implemented in fuzzyclust and discussed in [[25](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2007:cluster)]. 

Example 5.2: How many rules?

For the data of example [5.1], GK clustering and TS models are computed for c=2,…,8 clusters; the validity indices of the partition and the error of the model on validation data are tabulated:

```
counts = range(2, 9)
table = scan_n_clusters(
    GK(random_state=0, n_init=3),
    np.column_stack([x, y]),
    counts,
    indices=["PC", "XB"],
)
table["model RMSE"] = [
    np.sqrt(
        np.mean(
            (
                TSModel(antecedent="gk", n_rules=c, random_state=0)
                .fit(x[:, None], y)
                .predict(x_val[:, None])
                - y_val
            )
            ** 2
        )
    )
    for c in counts
]
print(table.round(4))

```

The partition coefficient is largest at c=3 (0.9320), the Xie–Beni index smallest at c=2 (0.04855): as clusters, two or three groups describe the data best. The model error tells a different story (fig. [5.5]): it falls from 0.2769 with two rules to 0.05629 with five and 0.05220 with eight, close to the noise level, 0.05; the decrease is not monotone (four rules, 0.08053, are worse than three, 0.07458), because each clustering finds a different partition. Five rules are therefore enough for the model, although the data would be “best” grouped into fewer clusters.

!

Figure 5.5. The number of rules. Cluster validity indices (a, b) judge the grouping of the data; the error of the model on validation data (c) judges how well the rules explain the output, and levels off at the noise level.



Example 5.3: Clustering antecedents for the pH process

The pH neutralization reactor (fig. [5.6], Appendix [A.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-272000A.1)) has a titration curve that is flat at both ends and very steep around neutrality. A NARX model with na=nb=1 is identified with six rules from three clustering engines and compared with the 24-rule zero-order grid of example [3.7](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-91001r7), all in free-run simulation on validation data:

![Diagram](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web45x.svg)

Figure 5.6. The pH neutralization reactor: base flowFNaOHin, pH of the effluent out.

```
candidates = {
    "grid 4x6, zero order": TSModel(n_sets=[4, 6], order=0),
    "GK, 6 rules": TSModel(antecedent="gk", n_rules=6, random_state=0),
    "GG, 6 rules": TSModel(antecedent="gg", n_rules=6, random_state=0),
    "modified GG, 6 rules": TSModel(
        antecedent="mgg", n_rules=6, random_state=0
    ),
}
results = {}
for name, ts in candidates.items():
    m = FuzzyNARX(ts, na=1, nb=1, output_names=["pH"], input_names=["F"]).fit(
        u_id, y_id
    )
    y_sim = m.simulate(u_val, y_val[:1], clip=True)
    results[name] = (m, y_sim, float(np.sqrt(np.mean((y_sim - y_val) ** 2))))
    print(
        f"{name:22s} rules = {m.model_.n_rules_:2d}, "
        f"free-run RMSE = {results[name][2]:.3f}"
    )

```

The modified Gath–Geva model (RMSE 0.1960) and the Gath–Geva model (0.2200) are much better than the grid (0.7048) with a quarter of its rules (fig. [5.7]); Gustafson–Kessel clusters of equal volume fit the very uneven pH data worse (0.6754), which is the reason Gath–Geva clusters of different sizes were introduced. Figure [5.8] shows the antecedent sets of the modified Gath–Geva model: they are the clusters themselves, narrow and dense where the titration curve is steep, wide where it is flat.

!

Figure 5.7. Six rules from Gath–Geva-type clustering predict the pH process in free run far better than a 24-rule grid; Gustafson–Kessel clusters of equal volume are less suited to the uneven data.

!

Figure 5.8. The antecedent sets of the modified Gath–Geva model are the clusters themselves; they are narrow where the pH process changes fast.

#### The model orders

The orders na, nb of a NARX model define the regressor and can be found before any model is built. The false-nearest-neighbor test is geometric (fig. [5.9]): if the regressor contains enough past values, the output is a function of it, and two samples whose regressors are close must have close outputs. If a regressor is missing, two samples can look close in the too-small regressor space and still have very different outputs; they are false neighbors, which an additional regressor would separate. The test finds, for every sample, its nearest neighbor in the regressor space and compares the distance of the outputs with the distance of the regressors; the percentage of false neighbors is tabulated for all orders, and the smallest orders with (nearly) no false neighbors are selected. The threshold of the test is a bound on the local gain of the unknown function. Feil, Abonyi and Szeifert [[36](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@feil:2004)] estimate this gain locally from a Gath–Geva clustering of the regression data, which removes the tuning parameter of the classical test; fuzzymbc delegates the computation to fuzzyclust (select_model_order).

![Figure 5.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web46x.svg)

Figure 5.9. The false-nearest-neighbor test. Two samples that are neighbors in a too-short regressor space but have very different outputs reveal a missing regressor; the order is increased until (almost) no false neighbors remain.



Example 5.4: The model order of the two-tank process

The false-nearest-neighbor table of the two-tank process is computed from data with a rich excitation:

```
res = select_model_order(u, y, max_na=3, max_nb=3, random_state=0)
print(res.table.round(1))
print("selected orders: n_a =", res.n_a, ", n_b =", res.n_b)

```

It selects na=2, nb=1, the true structure (fig. [5.10]). With an input held for many samples, input lags are nearly collinear and short FIR structures pass the test as well: order selection, too, needs a well designed experiment.

!

Figure 5.10. Percentage of false nearest neighbors for the ordersna(rows) and nb(columns): it drops to zero at the true structurena=2,nb=1.

#### Regressors and rules: orthogonal least squares

Given candidate regressors, orthogonal least squares (OLS) [[37](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@chen:1989)] selects them one by one. The difficulty of selection is that candidates are correlated: y(k−1) and y(k−2) carry largely the same information, and the contribution of a candidate depends on what is already in the model. OLS removes this dependence by orthogonalization: at each step every remaining candidate is orthogonalized against the selected ones (Gram–Schmidt), so only its new information remains, and the candidate with the largest error reduction ratio

| ERRj=(wjTy)2(wjTwj)(yTy) | (5.13) |
|---|---|

is taken, where wj is the orthogonalized candidate; ERRj is the fraction of the output variance that the candidate explains in addition to the selected ones. Selection stops when the remaining candidates explain little. Applied to the weighted regressors βi(z)φe of a TS model, the columns of the matrix Φg of fig. [4.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-116002r5), the summed ERR of each rule measures its contribution, and rules with negligible ERR can be removed [[38](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2003:semimech)]. Combined with genetic programming, OLS also selects nonlinear model terms [[39](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@madar:2005)]. 

Example 5.5: Regressor and rule selection for the gas furnace

OLS ranks the lagged inputs and outputs of the measured Box–Jenkins gas furnace data:

```
Phi, target, lag = make_regressors(bj.y, bj.u, na=4, nb=6, nk=1)
names = regressor_names(4, 6, 1)
ranking = ols_selection(
    Phi - Phi.mean(0), target[:, 0] - target.mean(), n_select=6, names=names
)
print(ranking)

```

It picks y(k−1) first, then y(k−2) and u(k−3): the dead time of the furnace appears without being told (fig. [5.11]). The rule ranking of a 3×3 grid model shows that a few rules carry most of the explained variance.

!

Figure 5.11. Error reduction ratios of the selected regressors (a) and of the rules of a grid model (b) for the measured Box–Jenkins data.

#### Keeping the partition interpretable

A partition is interpretable if its sets can be given distinct linguistic labels in a natural order: “low” must lie left of “medium”, and two sets that are practically identical do not deserve two labels. When the cores of the fuzzy sets are tuned by nonlinear optimization, the sets may change order, merge or leave the domain, and the linguistic labels lose their meaning. Ordering, a minimal distance between neighboring cores and the domain bounds are linear constraints on the cores, cj+1−cj≥δ, so they can be kept by constrained optimization. Ruspini partitions remain partitions of unity whatever their cores, so only the order and the distances need to be controlled. Clustering-based models need the analogous step after identification: clusters whose projections are nearly identical are merged, and sets that cover almost the whole domain are removed, which reduces the rule base and improves its readability [[25](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2007:cluster)]. 

Example 5.6: Keeping the linguistic meaning (first edition, Example 4.7)

The five cores of a Ruspini partition are tuned to data twice, without constraints and with ordering, a minimal distance δ=1 and the domain bounds:

```
free = minimize(
    lambda c: fit(c)[1], c0, method="Nelder-Mead", options={"maxiter": 3000}
)
delta = 1.0
A = np.diff(np.eye(5), axis=0)  # c_{j+1} - c_j >= delta, cores inside [0, 10]
ordered = minimize(
    lambda c: fit(c)[1],
    c0,
    method="SLSQP",
    bounds=[(0.0, 10.0)] * 5,
    constraints=[{"type": "ineq", "fun": lambda c: A @ c - delta}],
)

```

Without constraints two sets become practically identical (their cores are 0.07841 apart) and the last core leaves the data range; with the constraints the partition keeps five distinguishable sets at almost the same error (MSE 2.329×10−3 instead of 2.284×10−3, fig. [5.12]).

!

Figure 5.12. Unconstrained tuning merges two sets and moves a core out of the domain (a); linear constraints on the cores keep five meaningful sets at the same accuracy (b).

In fuzzymbc. The structure tools are collected in fuzzymbc.identify; the clustering engines come from fuzzyclust:

fuzzymbc.identify, fuzzyclust

TSModel(antecedent="mgg"|"gg"|"gk", n_rules=c); fuzzyclust.FCM, GK, GG with cluster_centers_, covariances_, membership_; fuzzyclust.validity.scan_n_clusters; select_model_order(u, y, max_na, max_nb); ols_selection(Phi, y, n_select, names); rule_reduction_ols(model, X, y).

In a nutshell: Antecedents and structure

- The antecedents define the operating regimes. Grid partitions are transparent but grow exponentially and waste rules where dynamic data never go; clustering places rules where the data are.
- Fuzzy c-means alternates weighted means and inverse-distance memberships; Gustafson–Kessel adapts a norm matrix to every cluster; Gath–Geva adds sizes and densities.
- A flat cluster in the product space is a local linear model: the eigenvector of its smallest covariance eigenvalue is the normal of the hyperplane. Projections of the clusters are the antecedent sets; the modified Gath–Geva algorithm avoids the projection error.
- A zero-order TS model with Gaussian sets is a normalized RBF network, a first-order one a local model network.
- The number of rules is chosen by the model error on validation data, aided by validity indices; the orders by false nearest neighbors; regressors and rules by OLS; constraints keep tuned partitions interpretable.

### Questions

1.
Why do the data of a dynamic process fill only a small part of the regressor space?

2.
Derive the membership update of ([5.3]) from the Lagrangian of ([5.2]) with the constraint ∑ ⁡iμi,k=1.

3.
Why does the Gustafson–Kessel algorithm need the volume constraint det ⁡Ai=ρi?

4.
Show that the hyperplane ([5.6]) passes through the cluster center. When is ei,y=0, and what does it mean?

5.
Why are the antecedent sets obtained by projecting Gustafson–Kessel clusters only an approximation of the clusters, and how does the modified Gath–Geva algorithm avoid this?

6.
In example [5.2], why do the validity indices and the model error suggest different numbers of rules?

7.
What does the false-nearest-neighbor test conclude when an input is held constant for long periods? How would you change the experiment?
