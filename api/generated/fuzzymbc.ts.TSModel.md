> Takagi–Sugeno fuzzy model (zero- or first-order, MISO or MIMO). How the rule antecedents are obtained. None / "grid": Ruspini grid of triangular sets spanning the data (n_sets per antecedent variable, MATLAB gridinit);

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.TSModel.html

# fuzzymbc.ts.TSModel

classfuzzymbc.ts.TSModel(*antecedent=None*, *n_sets=3*, *n_rules=3*, *antecedent_features=None*, *consequent_features=None*, *order=1*, *estimation='local'*, *local_weight=0.5*, *constraints=None*, *ridge=1e-09*, *feature_names=None*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel)

Bases: [`FuzzyModelMixin`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.FuzzyModelMixin.html#fuzzymbc.ts.FuzzyModelMixin), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Takagi–Sugeno fuzzy model (zero- or first-order, MISO or MIMO).

Parameters:

**antecedent**[`None`](https://docs.python.org/3/builtins/constants.html#None), {“grid”, “mgg”, “gg”, “gk”} `or``Antecedent`, default=None

How the rule antecedents are obtained. `None`/`"grid"`: Ruspini grid of triangular sets spanning the data (`n_sets` per antecedent variable, MATLAB `gridinit`); `"mgg"`, `"gg"`, `"gk"`: product-space fuzzy clustering with `n_rules` clusters via [`fuzzyclust.models.TakagiSugeno`](https://complexsystemsintelligence.github.io/fuzzyclust/api/generated/fuzzyclust.models.TakagiSugeno.html#fuzzyclust.models.TakagiSugeno) (modified Gath–Geva, Gath–Geva or Gustafson–Kessel; Abonyi, Babuška & Szeifert 2002); an [`Antecedent`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Antecedent.html#fuzzymbc.membership.Antecedent) instance is used as given (expert rule base).

**n_sets**[`int`](https://docs.python.org/3/builtins/functions.html#int) or [sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int), default=3

Fuzzy sets per antecedent variable of a grid.

**n_rules**[`int`](https://docs.python.org/3/builtins/functions.html#int), default=3

Number of clusters (rules) of the clustering antecedents.

**antecedent_features, consequent_features**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Columns of `X` in the antecedents (scheduling variables) and in the consequents. Default: all columns.

**order**{0, 1}, default=1

Order of the consequents.

**estimation**{“local”, “global”, “combined”}, default=”local”

Objective of the consequent estimation (see `fuzzymbc.identify.consequents`). Sets `interpretation_`.

**local_weight**[`float`](https://docs.python.org/3/builtins/functions.html#float), default=0.5

Weight of the local objective in `"combined"` estimation.

**constraints**`LinearConstraints` or [`callable()`](https://docs.python.org/3/builtins/functions.html#callable), `optional`

Constraints on the rule-major parameter vector of each output; a callable receives the model (with antecedents fitted) and returns them.

**ridge**[`float`](https://docs.python.org/3/builtins/functions.html#float), default=1e-9

Tikhonov regularization of the consequent estimation.

**feature_names**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Names used in rule descriptions.

**random_state**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Seed of the clustering antecedents.

Attributes:

**antecedent_**`Antecedent`

**theta_**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)`of``shape` (`n_rules`, `n_consequent` + 1, `n_outputs`)

Rule consequents $[\mathbf{a}_i^T\ b_i]^T$.

**interpretation_**{“local”, “global”}

Whether the rules may be read one by one as local linear models.

**n_rules_, n_outputs_, n_features_in_**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Examples

```
>>> import numpy as np
>>> X = np.linspace(-1, 1, 101)[:, None]
>>> y = X[:, 0] ** 2
>>> m = TSModel(n_sets=5).fit(X, y)
>>> float(np.abs(m.predict(X) - y).max()) < 0.05
True
>>> J, d = m.linearize([0.5], method="lpv")      # local slope at 0.5
>>> round(float(J[0, 0]), 2)
1.0

```

propertycoef_

Local gains $\mathbf{a}_i$, shape `(c,q,n)` (zeros for unused inputs).

consequent_vector(*output=0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.consequent_vector)

Rule-major parameter vector of one output (layout of the constraint builders).

describe(*digits=3*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.describe)

Human-readable rule base.

firing_strengths(*X*, *normalize=True*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.firing_strengths)

(Normalized) degrees of fulfillment $\bar\beta_i(\mathbf{z}_k)$, shape `(N,c)`.

fit(*X*, *y*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.fit)

Identify the antecedents (unless given) and the consequents.

fit_antecedent(*X*, *y=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.fit_antecedent)

Fit (or set) the antecedents only; [`fit()`] calls it.

classmethodfrom_rules(*antecedent*, *theta*, *order=1*, *antecedent_features=None*, *consequent_features=None*, *n_features=None*, *interpretation='local'*, *feature_names=None*, *input_range=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.from_rules)

Build a model from an expert rule base without data.

classmethodfrom_system(*system*, *input_range=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.from_system)

A [`TSModel`] from a Takagi–Sugeno `fuzzymbc.fuzzy.FuzzySystem` (product t-norm).

The model columns are the antecedent inputs followed by the consequent inputs that are not antecedent inputs.

propertyintercept_

Local offsets $b_i$, shape `(c,q)`.

jacobian(*X*, *method='taylor'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.jacobian)

Derivative of the model output with respect to the inputs, shape `(N,q,n)`.

`"taylor"`: $\partial\hat y/\partial x_j=\sum_i\bar\beta_ia_{ij}
+\sum_i\hat y_i\,\partial\bar\beta_i/\partial x_j$ (exact derivative, book eq. 2.62); `"lpv"`: only the first term (the gain of the interpolated local model, book eq. 2.64).

local_models()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.local_models)

`(coef,intercept)` of the rules: arrays `(c,q,n)` and `(c,q)`.

local_predict(*X*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.local_predict)

Outputs of the local models, shape `(N,c,q)`.

predict(*X*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.predict)

Model output $\hat y=\sum_i\bar\beta_i\hat y_i$.

rule_table()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.rule_table)

Rule base as a [`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) (antecedent text and consequents).

set_consequents(*theta*, *interpretation='local'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.set_consequents)

Set the consequent parameters directly (expert knowledge, tests).

propertysystem_

The identified model as a `fuzzymbc.fuzzy.FuzzySystem` (first output).

The antecedent variables are linguistic variables, the rules carry constant (`order=0`) or affine consequents over the consequent variables; with clustering antecedents every rule has its own Gaussian term on every variable.

to_system(*output=0*, *output_name=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#TSModel.to_system)

The rule base of one output as a `fuzzymbc.fuzzy.FuzzySystem`.
