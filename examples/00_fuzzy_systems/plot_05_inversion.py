r"""
Inversion of a fuzzy model
==========================

Inverting a model means finding the input that produces a desired output:
for :math:`\hat y=f(x_1,x_2)` and a target :math:`y^*`, the value of the
manipulated input :math:`x_1` with :math:`f(x_1,x_2)=y^*` at the current
value of :math:`x_2`. This is the simplest model-based controller: if the
model were exact, the inverse would bring the output to the set point in one
step.

The inverse exists and is unique when the model is strictly monotone in the
inverted input. The figure shows a two-input Takagi–Sugeno model, its
sections :math:`f(x_1, x_2)` for three values of :math:`x_2` and the solutions
of :math:`f=y^*`: for :math:`x_2=0` and :math:`x_2=1` the section is monotone
and the inverse unique; for :math:`x_2=2` two inputs give the same output and
:meth:`~fuzzymbc.fuzzy.FuzzySystem.invert` returns the one closest to the
preferred value (the current input), the usual choice in control.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.fuzzy import FuzzySystem, LinguisticVariable
from fuzzymbc.plotting import PALETTE

# [snippet:invert]
x1 = LinguisticVariable.ruspini("x1", [0, 1, 2, 3], labels=["very low", "low", "high", "very high"])
x2 = LinguisticVariable.ruspini("x2", [0, 2], labels=["small", "large"])
terms = [{"x1": a, "x2": b} for a in x1.labels for b in x2.labels]
# rule outputs y = b_i (zero order): increasing in x1 for small x2, with a maximum for large x2
theta = np.array([[0.0], [0.0], [1.0], [2.5], [2.0], [3.2], [3.0], [1.0]])
model = FuzzySystem.takagi_sugeno([x1, x2], terms, theta)
target = 1.6
solutions = {}
for z in (0.0, 1.0, 2.0):
    value, ok = model.invert(target, [1.0, z], index=0, prefer=1.0)
    solutions[z] = value
    print(f"x2 = {z}: x1 = {value:.3f} (reached: {ok})")
# [/snippet:invert]

g = np.linspace(0, 3, 301)
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for k, z in enumerate((0.0, 1.0, 2.0)):
    yz = model.predict(np.column_stack([g, np.full_like(g, z)]))
    ax.plot(g, yz, color=PALETTE[k], lw=1.6, label=f"$x_2={z:g}$")
    cross = np.flatnonzero(np.sign(yz[:-1] - target) != np.sign(yz[1:] - target))
    for c in cross:
        ax.plot(g[c], target, "o", color=PALETTE[k], mfc="white", ms=6)
    ax.plot(solutions[z], target, "o", color=PALETTE[k], ms=5)
ax.axhline(target, color="black", lw=0.8, ls="--")
ax.text(0.05, target + 0.08, r"target $y^*$", fontsize=8)
ax.axvline(1.0, color="#999999", lw=0.8, ls=":")
ax.text(1.02, 0.1, "preferred (current) $x_1$", fontsize=7, color="#666666")
ax.set_xlabel("$x_1$ (manipulated input)")
ax.set_ylabel(r"$\hat y$")
ax.legend(fontsize=8, loc="upper left")
fig.tight_layout()

RESULTS = {"inv_x2_0": solutions[0.0], "inv_x2_1": solutions[1.0], "inv_x2_2": solutions[2.0]}
