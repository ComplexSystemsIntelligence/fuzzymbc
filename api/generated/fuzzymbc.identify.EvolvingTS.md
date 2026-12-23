> Evolving Takagi–Sugeno model (eTS) with locally weighted recursive least squares. Spread of the Gaussian antecedents in the normalized input space. Initial covariance of a new rule’s consequent estimator.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.EvolvingTS.html

# fuzzymbc.identify.EvolvingTS

classfuzzymbc.identify.EvolvingTS(*radius=0.3*, *omega=1000.0*, *input_range=None*, *max_rules=None*, *low_potential=True*, *feature_names=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/evolving.html#EvolvingTS)

Bases: [`TSModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.TSModel.html#fuzzymbc.ts.TSModel)

Evolving Takagi–Sugeno model (eTS) with locally weighted recursive least squares.

Parameters:

**radius**[`float`](https://docs.python.org/3/builtins/functions.html#float), default=0.3

Spread of the Gaussian antecedents in the normalized input space.

**omega**[`float`](https://docs.python.org/3/builtins/functions.html#float), default=1000

Initial covariance of a new rule’s consequent estimator.

**input_range**([`min`](https://docs.python.org/3/builtins/functions.html#min), [`max`](https://docs.python.org/3/builtins/functions.html#max)) `arrays`, `optional`

Normalization ranges of the inputs and the output (default: the range of the data passed to [`fit()`]; required by [`partial_fit()`] on a fresh model).

**max_rules**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

**low_potential**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values), default=True

Also create a rule when the potential of the sample is *lower* than that of every focal point and the sample is not described by any rule (the eTS+ condition of Angelov 2010, which lets the model follow a drift into a new operating region before data accumulate there).

Attributes:

**focal_points_**(`c`, `n` + 1) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Normalized focal points in the joint input–output space.

**n_rules_history_**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int)

Number of rules after every sample.

fit(*X*, *y*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/evolving.html#EvolvingTS.fit)

Identify the antecedents (unless given) and the consequents.

partial_fit(*x*, *y*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/evolving.html#EvolvingTS.partial_fit)

Process one sample.
