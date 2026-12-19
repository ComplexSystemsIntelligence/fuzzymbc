r"""
Takagi–Sugeno inference: interpolation of local models
======================================================

A Takagi–Sugeno model describes a nonlinear function by local models, each
valid in a fuzzy region of the input space, and blends them with the
normalized degrees of fulfillment :math:`\beta_i(x)`:

.. math::
    \hat y(x)=\sum_{i=1}^{c}\beta_i(x)\,(a_i x+b_i).

The example approximates :math:`y=\sin(x)+0.1x^2` on :math:`[-3,3]` with five
rules. With constant consequents (zero order) the model interpolates between
five numbers; with affine consequents (first order) it interpolates between
five lines, and far fewer rules reach the same accuracy. The shape of the
membership functions decides *how* the local models are blended: Ruspini
triangles give piecewise interpolation between two neighbouring rules,
Gaussians blend all rules smoothly.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.fuzzy import FuzzySystem, LinguisticVariable
from fuzzymbc.plotting import PALETTE


def f(x):
    return np.sin(x) + 0.1 * x**2


x = np.linspace(-3, 3, 301)
X = x[:, None]

# [snippet:ts]
peaks = np.linspace(-3, 3, 5)
xvar = LinguisticVariable.ruspini(
    "x", peaks, labels=["NB", "NS", "ZE", "PS", "PB"]
)
rule_terms = [{"x": lab} for lab in xvar.labels]
# first order: tangents of f at the peaks
# zero order: values of f at the peaks
df = np.cos(peaks) + 0.2 * peaks
theta1 = np.column_stack([df, f(peaks) - df * peaks])
ts1 = FuzzySystem.takagi_sugeno([xvar], rule_terms, theta1)
ts0 = FuzzySystem.takagi_sugeno([xvar], rule_terms, f(peaks)[:, None])
print(ts1)
# [/snippet:ts]

gauss = LinguisticVariable.gaussian(
    "x", peaks, 0.75 * np.diff(peaks)[0] / 1.18, labels=xvar.labels
)
ts1g = FuzzySystem.takagi_sugeno([gauss], rule_terms, theta1)

fig, axes = plt.subplots(
    2, 2, figsize=(10, 5.6), sharex=True, height_ratios=[1, 2.2]
)
for col, (var, model, title) in enumerate(
    [(xvar, ts1, "Ruspini triangles"), (gauss, ts1g, "Gaussian sets")]
):
    B = model.firing_strengths(X)
    for i in range(5):
        axes[0, col].plot(x, B[:, i], color=PALETTE[i], lw=1.3)
        axes[0, col].text(
            peaks[i],
            1.05,
            var.labels[i],
            ha="center",
            fontsize=8,
            color=PALETTE[i],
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
            color=PALETTE[i],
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
            color=PALETTE[3],
            lw=1.2,
            ls="-.",
            label="zero-order TS",
        )
        ax.plot(peaks, f(peaks), "o", color=PALETTE[3], ms=4)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(
        f"({'cd'[col]}) local models (dashed) and model output", fontsize=9
    )
    ax.legend(fontsize=7, loc="upper center")
fig.tight_layout()

# %%
# Accuracy versus the number of rules for zero- and first-order models
# identified from data (least squares, Ruspini partitions).
ns = range(2, 13)
err = {0: [], 1: []}
for n in ns:
    for order in (0, 1):
        m = TSModel(n_sets=n, order=order, estimation="global").fit(X, f(x))
        err[order].append(float(np.sqrt(np.mean((m.predict(X) - f(x)) ** 2))))
fig, ax = plt.subplots(figsize=(5, 3))
ax.semilogy(
    list(ns), err[0], "o-", color=PALETTE[3], label="zero order (singletons)"
)
ax.semilogy(
    list(ns), err[1], "s-", color=PALETTE[0], label="first order (affine)"
)
ax.set_xlabel("number of rules")
ax.set_ylabel("RMSE")
ax.legend(fontsize=8)
fig.tight_layout()

RESULTS = {
    "ts_rmse_first": float(np.sqrt(np.mean((ts1.predict(X) - f(x)) ** 2))),
    "ts_rmse_zero": float(np.sqrt(np.mean((ts0.predict(X) - f(x)) ** 2))),
    "ts_rmse_gauss": float(np.sqrt(np.mean((ts1g.predict(X) - f(x)) ** 2))),
    "ts_rules_first_5": err[1][3],
    "ts_rules_zero_5": err[0][3],
}
print(RESULTS)
