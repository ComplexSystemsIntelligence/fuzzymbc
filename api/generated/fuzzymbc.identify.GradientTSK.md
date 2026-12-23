> First-order TSK model trained by MBGD-RDA. Weight of the ell_2 penalty on the consequent slopes. Probability of dropping a rule in a mini-batch. AdaBound’s limiting SGD learning rate (None: plain Adam).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.GradientTSK.html

# fuzzymbc.identify.GradientTSK

classfuzzymbc.identify.GradientTSK(*n_rules=5*, *epochs=300*, *batch_size=64*, *learning_rate=0.01*, *l2=0.05*, *drop_rule=0.5*, *final_lr=0.1*, *init='kmeans'*, *random_state=None*, *feature_names=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/gradient.html#GradientTSK)

Bases: [`TSModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.TSModel.html#fuzzymbc.ts.TSModel)

First-order TSK model trained by MBGD-RDA.

Parameters:

**n_rules**[`int`](https://docs.python.org/3/builtins/functions.html#int), default=5

**epochs**[`int`](https://docs.python.org/3/builtins/functions.html#int), default=300

**batch_size**[`int`](https://docs.python.org/3/builtins/functions.html#int), default=64

**learning_rate**[`float`](https://docs.python.org/3/builtins/functions.html#float), default=0.01

**l2**[`float`](https://docs.python.org/3/builtins/functions.html#float), default=0.05

Weight of the $\ell_2$ penalty on the consequent slopes.

**drop_rule**[`float`](https://docs.python.org/3/builtins/functions.html#float), default=0.5

Probability of dropping a rule in a mini-batch.

**final_lr**[`float`](https://docs.python.org/3/builtins/functions.html#float), default=0.1

AdaBound’s limiting SGD learning rate (`None`: plain Adam).

**init**{“kmeans”, “grid”}

Initialization of the centers (spreads from the cluster scatter).

**random_state**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

fit(*X*, *y*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/gradient.html#GradientTSK.fit)

Identify the antecedents (unless given) and the consequents.
