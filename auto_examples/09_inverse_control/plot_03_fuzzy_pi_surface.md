> A fuzzy controller with two inputs, the control error e(k) and its change Δ e(k), and one output, the change of the manipulated variable Δ u(k).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_03_fuzzy_pi_surface.html

# A fuzzy PI-type controller

A fuzzy controller with two inputs, the control error $e(k)$ and its change $\Delta e(k)$, and one output, the change of the manipulated variable $\Delta u(k)$. Each input has three linguistic terms (*negative*, *zero*, *positive*), the output five, and nine rules form the classical diagonal rule table. Since the output is the *change* of the input, the controller is a nonlinear PI-type controller in velocity form.

For one input, $e=0.4$, $\Delta e=-0.15$, the figure shows the four steps of the inference: fuzzification, the degree of fulfillment of the active rules (minimum t-norm), the implication (each output set cut at the degree of fulfillment) and the aggregation with the centroid defuzzification. The second figure is the control surface of the controller, the nonlinear static map $\Delta u=f(e,\Delta e)$ that the rules define, for two defuzzification methods.

```Python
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
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [PANNON_BLUE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PANNON_BLUE.html#fuzzymbc.plotting.PANNON_BLUE)

# [snippet:controller]
labels3 = ["negative", "zero", "positive"]
e = LinguisticVariable.ruspini("e", [-1, 0, 1], labels=labels3)
de = LinguisticVariable.ruspini("Δe", [-1, 0, 1], labels=labels3)
du = LinguisticVariable(
    "Δu",
    [
        Triangular(-1.5, -1, -0.5, label="NB"),
        Triangular(-1, -0.5, 0, label="NS"),
        Triangular(-0.5, 0, 0.5, label="ZE"),
        Triangular(0, 0.5, 1, label="PS"),
        Triangular(0.5, 1, 1.5, label="PB"),
    ],
    universe=(-1.5, 1.5),
)
out = {-2: "NB", -1: "NS", 0: "ZE", 1: "PS", 2: "PB"}
level = {"negative": -1, "zero": 0, "positive": 1}
rules = RuleBase.grid(
    {"e": labels3, "Δe": labels3},
    lambda t: Term(out[level[t["e"]] + level[t["Δe"]]]),
)  # diagonal rule table
controller = FuzzySystem(
    [e, de],
    rules,
    output=du,
    inference=Inference(
        and_="min",
        implication="min",
        aggregation="max",
        defuzzification="centroid",
    ),
)
print(controller)
x0 = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0.4, -0.15])
print("Δu =", controller.predict([x0])[0])
# [/snippet:controller]

```

```
Mamdani fuzzy system: 2 inputs (e, Δe), 9 rules, output Δu
R1: if e is negative and Δe is negative then Δu is NB
R2: if e is negative and Δe is zero then Δu is NS
R3: if e is negative and Δe is positive then Δu is ZE
R4: if e is zero and Δe is negative then Δu is NS
R5: if e is zero and Δe is zero then Δu is ZE
R6: if e is zero and Δe is positive then Δu is PS
R7: if e is positive and Δe is negative then Δu is ZE
R8: if e is positive and Δe is zero then Δu is PS
R9: if e is positive and Δe is positive then Δu is PB
Δu = 0.11016132708295562

```

The four inference steps for the input x0.

```Python
w = controller.degrees([x0])[0]
active = [np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)(w > 1e-9)
yg, M = controller.rule_outputs(x0)
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    len(active) + 1, 3, figsize=(9, 1.45 * (len(active) + 1) + 0.4)
)
xe = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-1.3, 1.3, 400)
for r, i in enumerate(active):
    rule = controller.rules[i]
    for col, (var, val) in enumerate([(e, x0[0]), (de, x0[1])]):
        ax = axes[r, col]
        term = var[rule.antecedent[var.name]]
        mu = term(xe)
        ax.plot(xe, mu, color=[PANNON_BLUE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PANNON_BLUE.html#fuzzymbc.plotting.PANNON_BLUE), lw=1.2)
        lvl = float(term([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([val])).item())
        ax.fill_between(
            xe, [np.minimum](https://numpy.org/doc/stable/reference/generated/numpy.minimum.html#numpy.minimum)(mu, lvl), color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[col], alpha=0.35
        )
        ax.axvline(val, color="black", lw=0.8, ls="--")
        ax.axhline(lvl, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[col], lw=0.8)
        ax.set_ylim(0, 1.08)
        ax.set_yticks([0, 1])
        ax.text(-1.25, 0.82, f"{var.name} is {term.label}", fontsize=7)
        if r < len(active) - 1:
            ax.set_xticklabels()
    ax = axes[r, 2]
    B = du[rule.consequent.label]
    ax.plot(yg, B(yg), color=[PANNON_BLUE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PANNON_BLUE.html#fuzzymbc.plotting.PANNON_BLUE), lw=1.0)
    ax.fill_between(yg, M[i], color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[2], alpha=0.45)
    ax.text(
        -1.45, 0.82, f"R{i + 1}: Δu is {B.label}, w={w[i]:.2f}", fontsize=7
    )
    ax.set_ylim(0, 1.08)
    ax.set_yticks([0, 1])
    ax.set_xticklabels()
axes[0, 0].set_title("fuzzification of e", fontsize=9)
axes[0, 1].set_title("fuzzification of Δe", fontsize=9)
axes[0, 2].set_title("implication (min)", fontsize=9)
for ax in axes[-1, :2]:
    ax.axis("off")
ax = axes[-1, 2]
yg, mu = controller.output_set(x0)
yc = controller.predict([x0])[0]
ax.fill_between(yg, mu, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1], alpha=0.5)
ax.axvline(yc, color="black", lw=1.2)
ax.text(yc + 0.05, 0.75, f"centroid Δu={yc:.3f}", fontsize=7)
ax.set_ylim(0, 1.08)
ax.set_title("aggregation (max) and defuzzification", fontsize=9)
ax.set_xlabel("Δu")
axes[-1, 0].text(
    0.0,
    0.5,
    f"input: e = {x0[0]},  Δe = {x0[1]}\nminimum t-norm, centroid",
    transform=axes[-1, 0].transAxes,
    fontsize=8,
    va="center",
)
fig.tight_layout()

```

![fuzzification of e, fuzzification of Δe, implication (min), aggregation (max) and defuzzification](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_03_fuzzy_pi_surface_001.png)

Control surfaces: centroid and mean-of-maximum defuzzification.

```Python
g = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-1, 1, 41)
E, D = [np.meshgrid](https://numpy.org/doc/stable/reference/generated/numpy.meshgrid.html#numpy.meshgrid)(g, g)
X = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([E.ravel(), D.ravel()])
fig = [plt.figure](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.figure.html#matplotlib.pyplot.figure)(figsize=(10, 3.8))
for k, (meth, title) in enumerate(
    [("centroid", "(a) centroid"), ("mom", "(b) mean of maximum")]
):
    fs = FuzzySystem(
        [e, de],
        rules,
        output=du,
        inference=Inference(and_="min", defuzzification=meth),
    )
    Z = fs.predict(X).reshape(E.shape)
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    ax.plot_surface(
        E, D, Z, cmap="Blues", edgecolor=[PANNON_BLUE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PANNON_BLUE.html#fuzzymbc.plotting.PANNON_BLUE), lw=0.2, alpha=0.9
    )
    ax.set_xlabel("e")
    ax.set_ylabel("Δe")
    ax.set_zlabel("Δu")
    ax.set_title(title, fontsize=9)
    ax.view_init(25, -125)
    ax.set_xticks([-1, 0, 1])
    ax.set_yticks([-1, 0, 1])
    ax.set_zticks([-1, 0, 1])
fig.tight_layout()

RESULTS = {"mam_du": float(yc), "mam_n_active": int(active.size)}

```

![(a) centroid, (b) mean of maximum](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_03_fuzzy_pi_surface_002.png)

**Total running time of the script:** (0 minutes 1.917 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
