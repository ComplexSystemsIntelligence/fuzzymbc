> A model y=f(x) answers the question what output does this input give? A controller asks the opposite question: which input gives the desired output? The answer is the inverse function, x^*=f^-1(y^*).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_05_inversion.html

# Inversion of a fuzzy model

A model $y=f(x)$ answers the question *what output does this input give?* A controller asks the opposite question: *which input gives the desired output?* The answer is the inverse function, $x^*=f^{-1}(y^*)$.

(a) One input. Three rules on a Ruspini partition with affine consequents define a monotone, piecewise smooth curve. For a target $y^*$ the inverse $x^*=f^{-1}(y^*)$ is read off the curve backwards: go horizontally from $y^*$ to the curve and down to the input axis.

(b) Two inputs. For $\hat y=f(x_1,x_2)$ the controller manipulates $x_1$, while $x_2$ is given (a measured disturbance, a past output). The inverse is taken with respect to $x_1$ at the current $x_2$: $x_1^*=f^{-1}(y^*;x_2)$. It exists and is unique where the section $f(\cdot,x_2)$ is strictly monotone. For $x_2=2$ the section has a maximum and two inputs give the target; the one closest to the preferred value (the current input) is returned, the usual choice in control.

![(a) one input: read the curve backwards, (b) two inputs: invert in $x_1$ at the given $x_2$](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_05_inversion_001.png)

```
x* = f^-1(3.0) = 2.159; check: f(x*) = 3.000
x2 = 0.0: x1* = 1.600 (reached: True)
x2 = 1.0: x1* = 0.914 (reached: True)
x2 = 2.0: x1* = 0.640 (reached: True)

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.fuzzy import FuzzySystem, LinguisticVariable
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)

# [snippet:invert1]
x = LinguisticVariable.ruspini(
    "x", [0, 2, 4], labels=["low", "medium", "high"]
)
# rules: IF x is low THEN y = 0.3x + 1
#        IF x is medium THEN y = 1.5x - 0.4
#        IF x is high THEN y = 0.4x + 4
f = FuzzySystem.takagi_sugeno(
    [x],
    [{"x": "low"}, {"x": "medium"}, {"x": "high"}],
    [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[0.3, 1.0], [1.5, -0.4], [0.4, 4.0]]),
)
y_target = 3.0
x_star, ok = f.invert(y_target, [1.0], index=0)  # x* = f^{-1}(y*)
print(
    f"x* = f^-1({y_target}) = {x_star:.3f}; "
    f"check: f(x*) = {f.predict([[x_star]])[0]:.3f}"
)
# [/snippet:invert1]

# [snippet:invert]
x1 = LinguisticVariable.ruspini(
    "x1", [0, 1, 2, 3], labels=["very low", "low", "high", "very high"]
)
x2 = LinguisticVariable.ruspini("x2", [0, 2], labels=["small", "large"])
terms = [{"x1": a, "x2": b} for a in x1.labels for b in x2.labels]
# zero-order rules: increasing in x1 for small x2, with a maximum for large x2
theta = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[0.0], [0.0], [1.0], [2.5], [2.0], [3.2], [3.0], [1.0]])
model = FuzzySystem.takagi_sugeno([x1, x2], terms, theta)
target = 1.6
solutions = {}
for z in (0.0, 1.0, 2.0):
    value, ok = model.invert(
        target, [1.0, z], index=0, prefer=1.0
    )  # x1* = f^{-1}(y*; x2)
    solutions[z] = value
    print(f"x2 = {z}: x1* = {value:.3f} (reached: {ok})")
# [/snippet:invert]

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(10, 3.6))
ax = axes[0]
g = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(0, 4, 301)
ax.plot(g, f.predict(g[:, None]), color="black", lw=1.8, label="$y=f(x)$")
ax.annotate(
    "",
    xy=(x_star, y_target),
    xytext=(0, y_target),
    arrowprops=dict(arrowstyle="->", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1], lw=1.2),
)
ax.annotate(
    "",
    xy=(x_star, 0),
    xytext=(x_star, y_target),
    arrowprops=dict(arrowstyle="->", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1], lw=1.2),
)
ax.plot(x_star, y_target, "o", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1])
ax.text(0.1, y_target + 0.15, r"target $y^*$", fontsize=8, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1])
ax.text(
    x_star + 0.08, 0.2, r"$x^*=f^{-1}(y^*)$", fontsize=8, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1]
)
ax.set_xlim(0, 4)
ax.set_ylim(0, 6)
ax.set_xlabel("$x$")
ax.set_ylabel("$y$")
ax.set_title("(a) one input: read the curve backwards", fontsize=9)
ax = axes[1]
g = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(0, 3, 301)
for k, z in enumerate((0.0, 1.0, 2.0)):
    yz = model.predict([np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([g, [np.full_like](https://numpy.org/doc/stable/reference/generated/numpy.full_like.html#numpy.full_like)(g, z)]))
    ax.plot(g, yz, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[k], lw=1.6, label=f"$x_2={z:g}$")
    cross = [np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)(
        [np.sign](https://numpy.org/doc/stable/reference/generated/numpy.sign.html#numpy.sign)(yz[:-1] - target) != [np.sign](https://numpy.org/doc/stable/reference/generated/numpy.sign.html#numpy.sign)(yz[1:] - target)
    )
    for c in cross:
        ax.plot(g[c], target, "o", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[k], mfc="white", ms=6)
    ax.plot(solutions[z], target, "o", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[k], ms=5)
ax.axhline(target, color="black", lw=0.8, ls="--")
ax.text(0.05, target + 0.08, r"target $y^*$", fontsize=8)
ax.axvline(1.0, color="#999999", lw=0.8, ls=":")
ax.text(1.02, 0.1, "preferred (current) $x_1$", fontsize=7, color="#666666")
ax.set_xlabel("$x_1$ (manipulated input)")
ax.set_ylabel(r"$\hat y$")
ax.set_title("(b) two inputs: invert in $x_1$ at the given $x_2$", fontsize=9)
ax.legend(fontsize=8, loc="upper left")
fig.tight_layout()

RESULTS = {
    "inv1_x": float(x_star),
    "inv_x2_0": solutions[0.0],
    "inv_x2_1": solutions[1.0],
    "inv_x2_2": solutions[2.0],
}

```

**Total running time of the script:** (0 minutes 0.262 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
