# 6 Fuzzy models with multivariate membership functions

> Grid partitions place rules on lines parallel to the axes, and clustering places them where the data are, but neither guarantees that the model has exact local linear models with a simple relation to its parameters.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html

## Chapter 6
Fuzzy models with multivariate membership functions

Grid partitions place rules on lines parallel to the axes, and clustering places them where the data are, but neither guarantees that the model has exact local linear models with a simple relation to its parameters. Fuzzy models with multivariate membership functions (MMF models, Section [2.12](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-610002.12)) do: they partition the input space into simplices, triangles in two dimensions, and every simplex is an exact local linear model. The chapter first explains why such partitions suit dynamic processes and how the memberships are computed, with a worked example. It then shows how the model is built step by step from data, how the number of nodes is chosen, and how prior knowledge on monotonicity, stability and steady-state gains enters as linear constraints on the node values. The examples identify the gas furnace and the pH process; the pH model built here is inverted for control in Chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010).

### 6.1 Simplicial partitions and multivariate membership functions

Why simplices? The behavior of a dynamic process that matters most for control lies along its steady-state curve, the set of equilibria (us,ys), which is curved in the space of (u(k),y(k)). A grid partition can only follow it with rules aligned to the axes, and most of the grid cells see no data. Clusters follow it, but their projections lose the exact local models (Section [5.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1350005.3)). A partition into simplices, line segments in one dimension, triangles in two and tetrahedra in three, can follow any curve, its nodes can be placed where the model error is large, and inside every simplex the model is exactly affine. Because the model is piecewise affine, its gradients, the stability of its local models and its steady-state gains are linear functions of the node values, so prior knowledge about them keeps the identification a quadratic program, as in Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004).

Memberships as barycentric coordinates. In one dimension the idea is already familiar: a Ruspini partition of triangular fuzzy sets assigns a point between two neighboring peaks the memberships that interpolate linearly between them, and a zero-order TS model on it is the piecewise linear interpolation of its consequents. The multivariate generalization replaces the intervals by simplices. Let n1,…,nM be nodes in the input space and consider their Delaunay triangulation, the triangulation whose simplices have no node inside their circumscribed spheres, which avoids thin, elongated triangles. A point x inside a simplex with the vertices nv0,…,nvn is written uniquely as a convex combination of the vertices,

| x=∑l=0nμvl(x)nvl,∑l=0nμvl(x)=1,μvl≥0. | (6.1) |
|---|---|

These n+1 equations are linear in the n+1 unknown weights, the barycentric coordinates of x. They are the memberships of x in the rules attached to the vertices; all other memberships are zero. Each membership function is a pyramid with its peak at its node, falling linearly to zero at the neighboring nodes: a multivariate membership function, which cannot be written as a conjunction of one-dimensional fuzzy sets. The memberships form a partition of unity, so no normalization is needed.

The model. Every node carries a value pv, and the model is

| ŷ(x)=∑v=1Mμv(x)pv, | (6.2) |
|---|---|

a zero-order TS model with multivariate membership functions: the rule of node v reads “IF x is near nv THEN y=pv”. Inside a simplex s the barycentric coordinates are affine functions of x, so the model is affine, ŷ=gsTx+hs. The coefficients follow from the node values by a linear map: writing the extended vertex coordinates of the simplex as the rows of Ps=[nvlT1]l=0n and the vertex values as ps,

| [gs]=Ps−1ps. | (6.3) |
|---|---|

The model is continuous and piecewise affine, and every simplex is an exact local linear model; the local and the global interpretation of Section [2.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-570002.9) therefore coincide. For a dynamic model the inputs x are the regressors, for example x(k)=[u(k),y(k)]T for a first-order model y(k+1)=f(u(k),y(k)). 

Example 6.1: Barycentric coordinates by hand

Five nodes, the corners of the unit square and an inner node (0.6,0.4), are triangulated, and the node values are fitted to y=x12+x2. For the point x=(0.5,0.2) the triangle that contains it is found, and ([6.1]) is solved as a 3×3 linear system:

```
model = MMFModel(n_nodes=5, nodes=[[0.6, 0.4]]).fit(X, y)
x = np.array([0.5, 0.2])
s = model.find_simplex(x[None, :])[0]
# the three vertices of the triangle that contains x
V = model.nodes_[model.simplices_[s]]
# solve sum_l mu_l n_l = x and sum_l mu_l = 1
A = np.vstack([V.T, np.ones(3)])
mu = np.linalg.solve(A, np.append(x, 1.0))
mu_pkg = model.memberships(x[None, :])[0, model.simplices_[s]]
print("vertices:", np.round(V, 2).tolist())
print("by hand:", np.round(mu, 4), " MMFModel:", np.round(mu_pkg, 4))

```

The point lies in the triangle with the vertices (1,0), (0.6,0.4) and (0,0), and its memberships are 0.2000, 0.5000 and 0.3000, the same as those of MMFModel (fig. [6.1]a). Inside the triangle the model is the affine function ([6.3]):

```
# local model of the triangle: y = g1 x1 + g2 x2 + h
g1, g2, h = model.local_parameters()[s]
y_model = model.predict(x[None, :])[0]
y_local = g1 * x[0] + g2 * x[1] + h
y_nodes = mu @ model.values_[model.simplices_[s]]
print(f"y = {g1:.3f} x1 + {g2:.3f} x2 + {h:.3f}")
print(f"model {y_model:.4f}, local {y_local:.4f}, nodes {y_nodes:.4f}")

```

The local model y=1.017x1+0.4251x2−0.08348 gives the same output, 0.5101, as the membership-weighted node values: one formula, two readings (fig. [6.1]b).

!

Figure 6.1. Multivariate membership functions. (a) The Delaunay partition of five nodes; the memberships of the marked point are its barycentric coordinates in the shaded triangle. (b) The piecewise affine model over the triangles and the function it approximates.

### 6.2 Building the partition step by step

The nodes are not chosen in advance. The construction starts from a coarse partition, the corners of the data box and, in two dimensions, also the edge midpoints, and adds one node at a time where the model is worst (algorithm [6.1]). After every insertion the triangulation is updated, the memberships of all samples are recomputed, and the node values are re-estimated by least squares: the model ([6.2]) is linear in the node values, y^=Wp with Wkv=μv(xk), so this is one linear solve, or a quadratic program when constraints are imposed. The new node is placed at the error-weighted center of the simplex with the largest sum of squared errors,

| nnew=∑k∈S∗ek2xk∑k∈S∗ek2, | (6.4) |
|---|---|

so the partition is refined where the model is worst (fig. [6.2]).

![Figure 6.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web47x.svg)

Figure 6.2. Step-wise construction of a Delaunay (MMF) model. The error-weighted center of the simplex with the largest squared error becomes a new node, and the triangulation is updated.

How many nodes? Every new node decreases the error on the identification data, so the error alone cannot tell when to stop. After every insertion the mean squared error and an information criterion are recorded; the Bayesian information criterion

| BIC=Nln⁡MSE+Mln⁡N | (6.5) |
|---|---|

with M nodes and N samples adds a penalty for every parameter, and its minimum chooses the size of the model. The BIC penalizes more strongly than the Akaike criterion (2M instead of Mln ⁡N) and so favors smaller models, which suits a partition that should stay readable.

![Algorithm](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web48x.svg)

### 6.3 Prior knowledge as constraints on the node values

Because the coefficients of every local model are linear functions of the node values, every property of Section [3.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-77000doc) that is linear in the local coefficients is linear in the node values too. In simplex s the local model is ŷ=gsTx+hs with [gsThs]T=Ps−1ps, a linear function of the node values. For a first-order dynamic model y(k+1)=f(u(k),y(k)) the local model is y(k+1)=gs,uu(k)+gs,yy(k)+hs, and [[40](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2001:mmf)]:

- monotonicity: gs,u>0 and gs,y>0 in every simplex;
- stability of the local models along the steady-state curve: gs,y≤amax ⁡<1 in the simplices that the curve crosses;
- steady-state gain: in these simplices Ks=gs,u∕(1−gs,y) lies within the range of slopes of the known steady-state curve; with 1−gs,y>0 this is gs,u−Kmin ⁡(1−gs,y)≥0, gs,u−Kmax ⁡(1−gs,y)≤0.

Because the constraints depend on the triangulation, they are passed to MMFModel as a function of the model and re-evaluated at every step (stability_gain_constraints, gradient_constraints).

The shaded simplices of fig. [6.3] are those crossed by the steady-state curve: these local models describe the process near its equilibria, where it operates in steady state, so stability and gain constraints are imposed on them; monotonicity holds everywhere.

Inversion. Along the line {(u,y(k))} with fixed y(k) the model is piecewise linear in u, so the equation f(u,y(k))=y∗ is solved exactly, segment by segment; monotonicity in u guarantees a unique solution. This exact inversion is what makes MMF models attractive for the inverse-model control of Chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010).

![Figure 6.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web49x.svg)

Figure 6.3. Prior knowledge on a Delaunay partition of a first-order dynamic model y(k+1)=f(u(k),y(k)). The steady-state curve crosses some simplices; stability and gain constraints are imposed on their local models, monotonicity on all.

In a nutshell: MMF models

- Delaunay partition; every simplex an exact local linear model; local and global interpretation coincide.
- Nodes are inserted where the error is largest; BIC chooses the size.
- Monotonicity, stability and steady-state gains are linear constraints on the node values.
- Along a line of fixed y(k) the model is piecewise linear in u and is inverted exactly.

In fuzzymbc. The class MMFModel(n_nodes, nodes, constraints) builds the model; its methods memberships, local_parameters and find_simplex expose the structure. The functions stability_gain_constraints and gradient_constraints return the constraints of this section as functions of the current triangulation. 

Example 6.2: The gas furnace (first edition, Example 4.9)

A first-order MMF model y(k+1)=f(u(k−2),y(k)) of the measured Box–Jenkins furnace data is built step by step up to 30 nodes, and the size with the smallest BIC is selected:

```
mmf = MMFModel(n_nodes=30).fit(X, y)
h = mmf.history_
best = int(h["n_nodes"][np.argmin(h["ic"])])
model = MMFModel(n_nodes=best).fit(X, y)
mse = float(np.mean((model.predict(X) - y) ** 2))
print(f"BIC optimum: {best} nodes, MSE = {mse:.4f}")

```

The BIC is minimal with 9 nodes (fig. [6.4]); the inserted nodes lie inside the data cloud, which runs from the upper left to the lower right of the (u,y) plane because the gain of the furnace is negative. The one-step MSE of the selected model on the measured data is 0.1577 (fig. [6.5]).

!

Figure 6.4. MSE and BIC during the step-wise construction (a) and the selected Delaunay partition over the measured data (b).

!

Figure 6.5. One-step-ahead prediction of the selected MMF model on the measured gas furnace data.



Example 6.3: The pH process with prior knowledge (first edition, Example 4.10)

The pH reactor (fig. [A.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-272001r1)) is modeled by pH(k+1)=f(F(k),pH(k)). Three models with 25 nodes are built from the same data: from data only; with monotonicity and local stability; and additionally with the steady-state gains, taken from the slopes of the titration curve:

```
# node positions from the data-only construction
base = MMFModel(n_nodes=25).fit(X, y)
models = {"data only": base}
cases = [("monotone + stable", False), ("+ steady-state gains", True)]
for name, gain in cases:

    def cons(mod, g=gain):
        return stability_gain_constraints(mod, Fs, pHs, gain_constraints=g)

    m = MMFModel(n_nodes=25, nodes=base.nodes_, constraints=cons)
    models[name] = m.fit(X, y)

```

Monotonicity and local stability alone improve the steady state (RMS error 0.2047→0.1773) at the price of a slightly worse free-run prediction (RMSE 0.3204→0.3265): they restrict the model without adding information. The steady-state gains do add information, and the full set of constraints improves both the prediction (RMSE 0.2321) and, above all, the steady state (0.1516), which matters most in control (figs. [6.6] and [6.7]). The partitions differ little; the node values do: the data alone leave the values in sparsely visited regions free, and the constraints fix them where the physics is known.

!

Figure 6.6. Delaunay partitions of the three pH models with the steady-state curve; shaded simplices carry stable local models on the curve.

!

Figure 6.7. Free-run validation of the three MMF models: the model with steady-state gain constraints follows the process best.

The MMF model, its constrained identification and its use in control were introduced in [[40](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2001:mmf)]; piecewise-affine models obtained by clustering, a related class, are discussed in [[41](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@kenesei:2013)].

### Questions

1.
Show that the MMF model ([6.2]) is affine inside every simplex.

2.
Compute by hand the memberships of the point (0.25,0.5) in the triangle with vertices (0,0), (1,0), (0,1).

3.
Why are the local and the global interpretation of an MMF model the same?

4.
Which simplices must satisfy the stability constraint in fig. [6.3], and why only those?
