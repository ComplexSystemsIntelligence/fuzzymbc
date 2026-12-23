> Fuzzy models with multivariate membership functions (MMF; book Sections 2.3, 4.5). The input space is partitioned into simplices by a Delaunay triangulation of a set of nodes n_1,…,n_M.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/mmf.html

# `fuzzymbc.mmf`

Fuzzy models with multivariate membership functions (MMF; book Sections 2.3, 4.5).

The input space is partitioned into simplices by a Delaunay triangulation of a set of nodes $\mathbf{n}_1,\dots,\mathbf{n}_M$. Every node carries a multivariate (pyramid-shaped) membership function: inside a simplex $s$ with vertices $\mathbf{n}_{s_0},\dots,\mathbf{n}_{s_n}$ the memberships are the barycentric coordinates

$$
\begin{split}[\mu_{s_0}(\mathbf{x}),\dots,\mu_{s_n}(\mathbf{x})]=[\mathbf{x}^T\ 1]\,\mathbf{P}_s^{-1},\qquad
\mathbf{P}_s=\begin{bmatrix}\mathbf{n}_{s_0}^T&1\\ \vdots&\vdots\\ \mathbf{n}_{s_n}^T&1\end{bmatrix},\end{split}
$$

and they sum to one. With singleton consequents $p_v$ at the nodes the model $\hat y=\sum_v\mu_v(\mathbf{x})p_v$ is continuous and piecewise affine: each simplex is an exact local linear model $\hat y=\mathbf{g}_s^T\mathbf{x}+h_s$, $[\mathbf{g}_s^T\ h_s]^T=\mathbf{P}_s^{-1}\mathbf{p}_s$. The local and the global interpretation of the model therefore coincide, the inverse can be computed exactly, and prior knowledge on gains, monotonicity and stability is linear in the node values (Abonyi, Babuška & Szeifert, IEEE SMC-B 31 (2001) 755–767).

The step-wise rule construction algorithm (book Section 4.5.2) starts from a coarse partition and inserts a new node at the error-weighted center of the simplex with the largest squared error until the desired number of nodes is reached; MSE and information criteria are recorded along the way.

Multivariate membership functions on a Delaunay partition, node insertion, gradient, stability and gain constraints.

## Classes

| [`MMFModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.MMFModel.html#fuzzymbc.mmf.MMFModel)([n_nodes, nodes, constraints, ...]) | Fuzzy model with multivariate (simplicial) membership functions. |
|---|---|

## Functions

| [`gradient_constraints`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.gradient_constraints.html#fuzzymbc.mmf.gradient_constraints)(model[, lower, upper, ...]) | Bounds on the local gradients $\mathbf{g}_s$of selected simplices. |
|---|---|
| [`stability_gain_constraints`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.stability_gain_constraints.html#fuzzymbc.mmf.stability_gain_constraints)(model, us, ys, *) | Prior knowledge of the MMF pH model of the book (Example 4.10). |
