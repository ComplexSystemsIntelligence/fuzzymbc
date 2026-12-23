> Fuzzy model with multivariate (simplicial) membership functions. Number of nodes (rules) after the step-wise construction. Initial nodes.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.MMFModel.html

# fuzzymbc.mmf.MMFModel

classfuzzymbc.mmf.MMFModel(*n_nodes=20*, *nodes=None*, *constraints=None*, *criterion_penalty='bic'*, *feature_names=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#MMFModel)

Bases: [`FuzzyModelMixin`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.FuzzyModelMixin.html#fuzzymbc.ts.FuzzyModelMixin), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Fuzzy model with multivariate (simplicial) membership functions.

Parameters:

**n_nodes**[`int`](https://docs.python.org/3/builtins/functions.html#int), default=20

Number of nodes (rules) after the step-wise construction.

**nodes**(`M0`, `n`) [array_like](https://numpy.org/doc/stable/glossary.html#term-array_like), `optional`

Initial nodes. Default: the corners of the data box (and the edge midpoints in 2-D, as in the book’s Box–Jenkins example).

**constraints**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable), `optional`

`constraints(model)->LinearConstraints` on the node values; it is evaluated for the current triangulation at every step, so constraints can depend on the simplices (see [`gradient_constraints()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.gradient_constraints.html#fuzzymbc.mmf.gradient_constraints)).

**criterion_penalty**{“bic”, “aic”}, default=”bic”

Information criterion recorded in `history_`.

Attributes:

**nodes_**(`M`, `n`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**values_**(M,) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Node consequents $p_v$.

**simplices_**(`S`, n+1) [`int`](https://docs.python.org/3/builtins/functions.html#int)[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**history_**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`n_nodes`, `mse`, `ic` along the construction.

**interpretation_**“local”

Examples

```
>>> import numpy as np
>>> rng = np.random.default_rng(1)
>>> X = rng.uniform(0, 1, (300, 2)); y = np.sin(3 * X[:, 0]) + X[:, 1]
>>> m = MMFModel(n_nodes=25).fit(X, y)
>>> m.nodes_.shape, float(np.sqrt(np.mean((m.predict(X) - y) ** 2))) < 0.05
((25, 2), True)

```

find_simplex(*X*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#MMFModel.find_simplex)

Index of the simplex containing each sample (inputs are clipped to the node box).

firing_strengths(*X*)

Node memberships $\mu_v(\mathbf{x}_k)$, shape `(N,M)` (rows sum to one).

jacobian(*X*, *method='taylor'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#MMFModel.jacobian)

Gradient (identical for both interpretations), shape `(N,1,n)`.

local_parameters()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#MMFModel.local_parameters)

Local affine models of the simplices, `(S,n+1)`: rows $[\mathbf g_s^T\ h_s]$.

memberships(*X*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#MMFModel.memberships)

Node memberships $\mu_v(\mathbf{x}_k)$, shape `(N,M)` (rows sum to one).

refit(*X*, *y*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#MMFModel.refit)

Re-estimate the node values for the current nodes (e.g. with new constraints).

simplex_maps()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#MMFModel.simplex_maps)

`(vertices,M)` per simplex: local parameters are `M@values_[vertices]`.
