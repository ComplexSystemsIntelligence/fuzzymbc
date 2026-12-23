r"""
Mamdani inference step by step: adjusting a shower
==================================================

Everybody has controlled a shower. The knowledge used is linguistic: *if the
water is cold and the flow is weak, open the hot tap much*; *if the water is
hot, close the hot tap*. A Mamdani fuzzy system turns such rules into a
computation.

The system has two inputs, the water temperature (cold, good, hot) and the
flow (weak, good, strong), and one output, the change of the hot tap opening
in percent (NB, NS, ZE, PS, PB: from *close much* to *open much*). Nine rules
form a rule table.

For the input :math:`T=33\,^\circ\mathrm C`, :math:`F=6` l/min the first
figure shows the four steps of the inference: fuzzification, the degree of
fulfillment of the active rules (minimum t-norm), the implication (each
output set cut at the degree of fulfillment) and the aggregation with
centroid defuzzification. The second figure is the decision surface, the
nonlinear static map that the nine rules define, for two defuzzification
methods.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.fuzzy import (
    FuzzySystem,
    Inference,
    LinguisticVariable,
    RuleBase,
    Term,
    Triangular,
)
from fuzzymbc.plotting import PALETTE, PANNON_BLUE

# [snippet:shower]
temp = LinguisticVariable.ruspini(
    "T", [30, 38, 46], labels=["cold", "good", "hot"], unit="°C"
)
flow = LinguisticVariable.ruspini(
    "F", [4, 10, 16], labels=["weak", "good", "strong"], unit="l/min"
)
tap = LinguisticVariable(
    "dH",
    [
        Triangular(-15, -10, -5, label="NB"),
        Triangular(-10, -5, 0, label="NS"),
        Triangular(-5, 0, 5, label="ZE"),
        Triangular(0, 5, 10, label="PS"),
        Triangular(5, 10, 15, label="PB"),
    ],
    universe=(-15, 15),
    unit="%",
)
table = {
    "cold": {
        "weak": "PB",
        "good": "PS",
        "strong": "PS",
    },  # rule table: rows T, columns F
    "good": {"weak": "PS", "good": "ZE", "strong": "NS"},
    "hot": {"weak": "NS", "good": "NS", "strong": "NB"},
}
rules = RuleBase.grid(
    {"T": temp.labels, "F": flow.labels},
    lambda t: Term(table[t["T"]][t["F"]]),
)
shower = FuzzySystem(
    [temp, flow],
    rules,
    output=tap,
    inference=Inference(
        and_="min",
        implication="min",
        aggregation="max",
        defuzzification="centroid",
    ),
)
print(shower)  # the nine rules in words
x0 = np.array([33.0, 6.0])  # 33 °C, 6 l/min
print("change of the hot tap:", shower.predict([x0])[0], "%")
# [/snippet:shower]

# %%
# The four inference steps for the input x0.
w = shower.degrees([x0])[0]
active = np.flatnonzero(w > 1e-9)
yg, M = shower.rule_outputs(x0)
fig, axes = plt.subplots(
    len(active) + 1, 3, figsize=(9, 1.45 * (len(active) + 1) + 0.4)
)
ranges = [np.linspace(24, 52, 400), np.linspace(0, 20, 400)]
for r, i in enumerate(active):
    rule = shower.rules[i]
    for col, (var, val) in enumerate([(temp, x0[0]), (flow, x0[1])]):
        ax = axes[r, col]
        xe = ranges[col]
        term = var[rule.antecedent[var.name]]
        mu = term(xe)
        ax.plot(xe, mu, color=PANNON_BLUE, lw=1.2)
        lvl = float(term(np.array([val])).item())
        ax.fill_between(
            xe, np.minimum(mu, lvl), color=PALETTE[col], alpha=0.35
        )
        ax.axvline(val, color="black", lw=0.8, ls="--")
        ax.axhline(lvl, color=PALETTE[col], lw=0.8)
        ax.set_ylim(0, 1.08)
        ax.set_yticks([0, 1])
        ax.text(xe[0] + 0.3, 0.82, f"{var.name} is {term.label}", fontsize=7)
        if r < len(active) - 1:
            ax.set_xticklabels([])
    ax = axes[r, 2]
    B = tap[rule.consequent.label]
    ax.plot(yg, B(yg), color=PANNON_BLUE, lw=1.0)
    ax.fill_between(yg, M[i], color=PALETTE[2], alpha=0.45)
    ax.text(
        -14.5, 0.82, f"R{i + 1}: dH is {B.label}, w={w[i]:.2f}", fontsize=7
    )
    ax.set_ylim(0, 1.08)
    ax.set_yticks([0, 1])
    ax.set_xticklabels([])
axes[0, 0].set_title("water temperature T [°C]", fontsize=9)
axes[0, 1].set_title("flow F [l/min]", fontsize=9)
axes[0, 2].set_title("implication (min): change of the hot tap", fontsize=9)
for ax in axes[-1, :2]:
    ax.axis("off")
ax = axes[-1, 2]
yg, mu = shower.output_set(x0)
yc = shower.predict([x0])[0]
ax.fill_between(yg, mu, color=PALETTE[1], alpha=0.5)
ax.axvline(yc, color="black", lw=1.2)
ax.text(yc + 0.4, 0.75, f"centroid: {yc:.2f} %", fontsize=7)
ax.set_ylim(0, 1.08)
ax.set_title("aggregation (max) and defuzzification", fontsize=9)
ax.set_xlabel("dH [%]")
axes[-1, 0].text(
    0.0,
    0.5,
    f"input: T = {x0[0]:.0f} °C,  F = {x0[1]:.0f} l/min\nminimum t-norm, centroid",
    transform=axes[-1, 0].transAxes,
    fontsize=8,
    va="center",
)
fig.tight_layout()

# %%
# Decision surfaces: centroid and mean-of-maximum defuzzification.
Tg, Fg = np.meshgrid(np.linspace(26, 50, 41), np.linspace(1, 19, 41))
X = np.column_stack([Tg.ravel(), Fg.ravel()])
fig = plt.figure(figsize=(10, 3.8))
for k, (meth, title) in enumerate(
    [("centroid", "(a) centroid"), ("mom", "(b) mean of maximum")]
):
    fs = FuzzySystem(
        [temp, flow],
        rules,
        output=tap,
        inference=Inference(and_="min", defuzzification=meth),
    )
    Z = fs.predict(X).reshape(Tg.shape)
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    ax.plot_surface(
        Tg, Fg, Z, cmap="RdBu_r", edgecolor=PANNON_BLUE, lw=0.15, alpha=0.9
    )
    ax.set_xlabel("T [°C]")
    ax.set_ylabel("F [l/min]")
    ax.set_zlabel("dH [%]")
    ax.set_title(title, fontsize=9)
    ax.view_init(25, -125)
fig.tight_layout()

RESULTS = {"shower_dh": float(yc), "shower_n_active": int(active.size)}
