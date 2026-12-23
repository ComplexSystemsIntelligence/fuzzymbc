> A Takagi–Sugeno model describes a nonlinear function by local models, each valid in a fuzzy region of the input space, and blends them with the normalized degrees of fulfillment β_i(x):

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_03_takagi_sugeno.html

# Takagi–Sugeno inference: interpolation of local models

A Takagi–Sugeno model describes a nonlinear function by local models, each valid in a fuzzy region of the input space, and blends them with the normalized degrees of fulfillment $\beta_i(x)$:

$$
\hat y(x)=\sum_{i=1}^{c}\beta_i(x)\,(a_i x+b_i).
$$

The example approximates $y=\sin(x)+0.1x^2$ on $[-3,3]$ with five rules. With constant consequents (zero order) the model interpolates between five numbers; with affine consequents (first order) it interpolates between five lines, and far fewer rules reach the same accuracy. The shape of the membership functions decides *how* the local models are blended: Ruspini triangles give piecewise interpolation between two neighbouring rules, Gaussians blend all rules smoothly.

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.fuzzy import FuzzySystem, LinguisticVariable
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)

def f(x):
    return [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(x) + 0.1 * x**2

x = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-3, 3, 301)
X = x[:, None]

# [snippet:ts]
peaks = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-3, 3, 5)
xvar = LinguisticVariable.ruspini(
    "x", peaks, labels=["NB", "NS", "ZE", "PS", "PB"]
)
rule_terms = [{"x": lab} for lab in xvar.labels]
# first order: tangents of f at the peaks
# zero order: values of f at the peaks
df = [np.cos](https://numpy.org/doc/stable/reference/generated/numpy.cos.html#numpy.cos)(peaks) + 0.2 * peaks
theta1 = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([df, f(peaks) - df * peaks])
ts1 = FuzzySystem.takagi_sugeno([xvar], rule_terms, theta1)
ts0 = FuzzySystem.takagi_sugeno([xvar], rule_terms, f(peaks)[:, None])
print(ts1)
# [/snippet:ts]

gauss = LinguisticVariable.gaussian(
    "x", peaks, 0.75 * [np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)(peaks)[0] / 1.18, labels=xvar.labels
)
ts1g = FuzzySystem.takagi_sugeno([gauss], rule_terms, theta1)

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    2, 2, figsize=(10, 5.6), sharex=True, height_ratios=[1, 2.2]
)
for col, (var, model, title) in enumerate(
    [(xvar, ts1, "Ruspini triangles"), (gauss, ts1g, "Gaussian sets")]
):
    B = model.firing_strengths(X)
    for i in range(5):
        axes[0, col].plot(x, B[:, i], color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[i], lw=1.3)
        axes[0, col].text(
            peaks[i],
            1.05,
            var.labels[i],
            ha="center",
            fontsize=8,
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[i],
        )
    axes[0, col].set_ylim(0, 1.2)
    axes[0, col].set_ylabel(r"$\beta_i(x)$")
    axes[0, col].set_title(
        f"({'ab'[col]}) normalized degrees of fulfillment, {title}",
        fontsize=9,
    )
    ax = axes[1, col]
    ax.plot(x, f(x), color="black", lw=2.2, alpha=0.25, label="true function")
    for i in range(5):
        seg = (x > peaks[i] - 1.6) & (x < peaks[i] + 1.6)
        ax.plot(
            x[seg],
            theta1[i, 0] * x[seg] + theta1[i, 1],
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[i],
            lw=0.9,
            ls="--",
        )
    ax.plot(
        x, model.predict(X), color="black", lw=1.4, label="first-order TS"
    )
    if col == 0:
        ax.plot(
            x,
            ts0.predict(X),
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[3],
            lw=1.2,
            ls="-.",
            label="zero-order TS",
        )
        ax.plot(peaks, f(peaks), "o", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[3], ms=4)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(
        f"({'cd'[col]}) local models (dashed) and model output", fontsize=9
    )
    ax.legend(fontsize=7, loc="upper center")
fig.tight_layout()

```

![(a) normalized degrees of fulfillment, Ruspini triangles, (b) normalized degrees of fulfillment, Gaussian sets, (c) local models (dashed) and model output, (d) local models (dashed) and model output](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_03_takagi_sugeno_001.png)

```
first-order Takagi–Sugeno fuzzy system: 1 inputs (x), 5 rules, output y
R1: if x is NB then y = -1.59·x -4.011
R2: if x is NS then y = -0.2293·x -1.116
R3: if x is ZE then y = 1·x +0
R4: if x is PS then y = 0.3707·x +0.6664
R5: if x is PB then y = -0.39·x +2.211

```

Accuracy versus the number of rules for zero- and first-order models identified from data (least squares, Ruspini partitions).

```Python
ns = range(2, 13)
err = {0: , 1: }
for n in ns:
    for order in (0, 1):
        m = TSModel(n_sets=n, order=order, estimation="global").fit(X, f(x))
        err[order].append(float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((m.predict(X) - f(x)) ** 2))))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(5, 3))
ax.semilogy(
    list(ns), err[0], "o-", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[3], label="zero order (singletons)"
)
ax.semilogy(
    list(ns), err[1], "s-", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0], label="first order (affine)"
)
ax.set_xlabel("number of rules")
ax.set_ylabel("RMSE")
ax.legend(fontsize=8)
fig.tight_layout()

RESULTS = {
    "ts_rmse_first": float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ts1.predict(X) - f(x)) ** 2))),
    "ts_rmse_zero": float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ts0.predict(X) - f(x)) ** 2))),
    "ts_rmse_gauss": float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ts1g.predict(X) - f(x)) ** 2))),
    "ts_rules_first_5": err[1][3],
    "ts_rules_zero_5": err[0][3],
}
print(RESULTS)

```

![plot 03 takagi sugeno](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_03_takagi_sugeno_002.png)

```
{'ts_rmse_first': 0.137410383351254, 'ts_rmse_zero': 0.14845680730810432, 'ts_rmse_gauss': 0.21092252996902888, 'ts_rules_first_5': 0.008953799817968497, 'ts_rules_zero_5': 0.07213751648101488}

```

**Total running time of the script:** (0 minutes 0.502 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
