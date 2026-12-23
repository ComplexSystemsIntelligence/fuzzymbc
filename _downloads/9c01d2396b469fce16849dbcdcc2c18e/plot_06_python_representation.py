r"""
One representation for every fuzzy model
=========================================

Whether written by an expert or identified from data, every Takagi–Sugeno
model of the package can be read and edited as a
:class:`~fuzzymbc.fuzzy.FuzzySystem`: linguistic variables with their
membership functions, rules with antecedents and consequents, and inference
settings. The example identifies a model of the steady-state characteristic
of the pH reactor of the book by Gustafson–Kessel clustering, prints its rule
base, changes the consequent of one rule by hand and compares the two models.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.datasets import load_ph_titration
from fuzzymbc.fuzzy import Affine, Rule
from fuzzymbc.plotting import PALETTE, tag_data_source

tit = load_ph_titration()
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
    np.argmax([fs.inputs[0][j].peak for j in range(fs.n_rules)])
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

g = np.linspace(X.min(), X.max(), 400)[:, None]
fig, axes = plt.subplots(
    2, 1, figsize=(6.4, 5), sharex=True, height_ratios=[1, 2]
)
B = fs.firing_strengths(g)
for i in range(fs.n_rules):
    axes[0].plot(g, B[:, i], color=PALETTE[i], lw=1.3, label=f"R{i + 1}")
axes[0].set_ylabel(r"$\beta_i$")
axes[0].legend(fontsize=7, ncol=4)
axes[1].plot(X, y, ".", color="#aaaaaa", ms=3, label="titration data")
axes[1].plot(
    g, fs.predict(g), color="black", lw=1.4, label="identified model"
)
axes[1].plot(
    g,
    edited.predict(g),
    color=PALETTE[1],
    lw=1.2,
    ls="--",
    label="edited rule",
)
for i in range(fs.n_rules):
    c = fs.inputs[0][i].peak
    seg = np.linspace(c - 3, c + 3, 10)
    a, b = fs.local_models()[0][i, 0], fs.local_models()[1][i]
    axes[1].plot(seg, a * seg + b, color=PALETTE[i], lw=0.9, ls=":")
axes[1].set_ylim(2, 12)
axes[1].set_xlabel(r"$F_{NaOH}$ [l/min]")
axes[1].set_ylabel("pH")
axes[1].legend(fontsize=7)
tag_data_source(axes[1], measured=False)
fig.tight_layout()

RESULTS = {
    "repr_rmse": float(np.sqrt(np.mean((model.predict(X) - y) ** 2))),
    "repr_rules": fs.n_rules,
}
