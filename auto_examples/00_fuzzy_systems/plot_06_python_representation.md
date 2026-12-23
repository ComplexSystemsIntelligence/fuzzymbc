> Whether written by an expert or identified from data, every Takagi–Sugeno model of the package can be read and edited as a FuzzySystem: linguistic variables with their membership functions, rules with antecedents and consequents…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_06_python_representation.html

# One representation for every fuzzy model

Whether written by an expert or identified from data, every Takagi–Sugeno model of the package can be read and edited as a `FuzzySystem`: linguistic variables with their membership functions, rules with antecedents and consequents, and inference settings. The example identifies a model of the steady-state characteristic of the pH reactor of the book by Gustafson–Kessel clustering, prints its rule base, changes the consequent of one rule by hand and compares the two models.

![plot 06 python representation](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_06_python_representation_001.png)

```
first-order Takagi–Sugeno fuzzy system: 1 inputs (F), 4 rules, output pH
R1: if F is A1 then pH = 0.09658·F -39.94
R2: if F is A2 then pH = 1.694·F -869.7
R3: if F is A3 then pH = 0.2596·F -126.8
R4: if F is A4 then pH = 0.2886·F -140
LinguisticVariable('F', terms=['A1', 'A2', 'A3', 'A4'])
     if F       a_F           b
rule
1      A1  0.096577  -39.942885
2      A2  1.694453 -869.697727
3      A3  0.259568 -126.824434
4      A4  0.288588 -139.992761

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.datasets import [load_ph_titration](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_titration.html#fuzzymbc.datasets.load_ph_titration)
from fuzzymbc.fuzzy import Affine, Rule
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)

tit = [load_ph_titration](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_titration.html#fuzzymbc.datasets.load_ph_titration)()
mask = (tit.f_naoh > 505) & (tit.f_naoh < 530)
X, y = tit.f_naoh[mask][:, None], tit.ph[mask]

# [snippet:identify]
model = TSModel(
    antecedent="gk", n_rules=4, feature_names=["F"], random_state=0
).fit(X, y)
fs = model.to_system(
    output_name="pH"
)  # the identified model as a FuzzySystem
print(fs)  # rules with Gaussian terms and affine consequents
print(fs.inputs[0])  # the linguistic variable F and its terms
table = fs.rule_table()  # pandas DataFrame of the rule base
# [/snippet:identify]
print(table)

# [snippet:edit]
rules = list(fs.rules)
i = int(
    [np.argmax](https://numpy.org/doc/stable/reference/generated/numpy.argmax.html#numpy.argmax)([fs.inputs[0][j].peak for j in range(fs.n_rules)])
)  # the rule of the largest flows
old = rules[i].consequent
c = fs.inputs[0][i].peak
rules[i] = Rule(
    rules[i].antecedent,
    Affine({"F": 3 * old.coef["F"]}, old.intercept - 2 * old.coef["F"] * c),
    rules[i].weight,
)  # triple the slope of that rule around its center
from fuzzymbc.fuzzy import FuzzySystem  # noqa: E402

edited = FuzzySystem(
    fs.inputs, rules, output="pH", interpretation=fs.interpretation
)
# [/snippet:edit]

g = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(X.min(), X.max(), 400)[:, None]
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    2, 1, figsize=(6.4, 5), sharex=True, height_ratios=[1, 2]
)
B = fs.firing_strengths(g)
for i in range(fs.n_rules):
    axes[0].plot(g, B[:, i], color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[i], lw=1.3, label=f"R{i + 1}")
axes[0].set_ylabel(r"$\beta_i$")
axes[0].legend(fontsize=7, ncol=4)
axes[1].plot(X, y, ".", color="#aaaaaa", ms=3, label="titration data")
axes[1].plot(
    g, fs.predict(g), color="black", lw=1.4, label="identified model"
)
axes[1].plot(
    g,
    edited.predict(g),
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1],
    lw=1.2,
    ls="--",
    label="edited rule",
)
for i in range(fs.n_rules):
    c = fs.inputs[0][i].peak
    seg = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(c - 3, c + 3, 10)
    a, b = fs.local_models()[0][i, 0], fs.local_models()[1][i]
    axes[1].plot(seg, a * seg + b, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[i], lw=0.9, ls=":")
axes[1].set_ylim(2, 12)
axes[1].set_xlabel(r"$F_{NaOH}$ [l/min]")
axes[1].set_ylabel("pH")
axes[1].legend(fontsize=7)
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[1], measured=False)
fig.tight_layout()

RESULTS = {
    "repr_rmse": float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((model.predict(X) - y) ** 2))),
    "repr_rules": fs.n_rules,
}

```

**Total running time of the script:** (0 minutes 0.706 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
