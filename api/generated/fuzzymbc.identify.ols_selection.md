> Forward orthogonal least squares regressor selection (FROLS). At every step the candidate with the largest error reduction ratio is selected, where mathbf w_j is the candidate orthogonalized against the already selected…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.ols_selection.html

# fuzzymbc.identify.ols_selection

fuzzymbc.identify.ols_selection(*Phi*, *y*, *n_select=None*, *names=None*, *tol=1e-10*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/structure.html#ols_selection)

Forward orthogonal least squares regressor selection (FROLS).

At every step the candidate with the largest error reduction ratio

$$
\mathrm{ERR}_j=\frac{(\mathbf w_j^T\mathbf y)^2}{(\mathbf w_j^T\mathbf w_j)(\mathbf y^T\mathbf y)}
$$

is selected, where $\mathbf w_j$ is the candidate orthogonalized against the already selected regressors (modified Gram–Schmidt).

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

Selected regressors in order, with their ERR and cumulative ERR.

Examples

```
>>> rng = np.random.default_rng(0)
>>> X = rng.normal(size=(200, 5)); y = 2 * X[:, 3] - X[:, 1]
>>> ols_selection(X, y, 2)["index"].tolist()
[3, 1]

```

## Examples using `fuzzymbc.identify.ols_selection`

!

[Regressor and rule selection by orthogonal least squares (book Section 4.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_03_ols_structure.html)

Regressor and rule selection by orthogonal least squares (book Section 4.3)
