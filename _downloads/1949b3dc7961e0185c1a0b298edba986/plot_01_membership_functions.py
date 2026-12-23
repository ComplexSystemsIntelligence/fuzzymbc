r"""
Membership functions and linguistic variables
=============================================

The six membership function classes of :mod:`fuzzymbc.fuzzy.sets` and two
ways to partition the range of a variable into linguistic terms: a Ruspini
partition of triangles (the memberships of every value sum to one) and a
partition of Gaussian sets. A crisp value is *fuzzified* by reading its
membership in every term.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.fuzzy import (
    Gaussian,
    GeneralizedBell,
    LinguisticVariable,
    Sigmoid,
    Singleton,
    Trapezoidal,
    Triangular,
)
from fuzzymbc.plotting import PALETTE

# [snippet:sets]
mfs = [
    Triangular(2, 4, 6),
    Trapezoidal(1, 3, 5, 8),
    Gaussian(5, 1.2),
    GeneralizedBell(2, 3, 5),
    Sigmoid(2.0, 5),
    Singleton(5),
]
T = LinguisticVariable.ruspini(
    "T", [20, 40, 60, 80], labels=["cold", "cool", "warm", "hot"], unit="°C"
)
print(
    T.fuzzify(47.0)
)  # {'cold': 0.0, 'cool': 0.65, 'warm': 0.35, 'hot': 0.0}
# [/snippet:sets]

x = np.linspace(0, 10, 801)
fig, axes = plt.subplots(2, 3, figsize=(10, 4.6), sharey=True)
for ax, mf, c in zip(axes.ravel(), mfs, PALETTE, strict=False):
    if isinstance(mf, Singleton):
        ax.vlines(mf.value, 0, 1, color=c, lw=2)
        ax.plot([0, 10], [0, 0], color=c, lw=1.4)
    else:
        ax.plot(x, mf(x), color=c, lw=1.6)
        ax.fill_between(x, mf(x), color=c, alpha=0.12)
    ax.set_title(repr(mf).replace(", label=''", ""), fontsize=8)
    ax.set_ylim(-0.03, 1.12)
for ax in axes[:, 0]:
    ax.set_ylabel(r"$\mu(x)$")
for ax in axes[1]:
    ax.set_xlabel("x")
fig.tight_layout()

# %%
# A Ruspini partition and a Gaussian partition of the same variable; the
# dashed line marks the fuzzified value 47 °C.
G = LinguisticVariable.gaussian(
    "T", [20, 40, 60, 80], 8.5, labels=T.labels, unit="°C"
)
fig, axes = plt.subplots(1, 2, figsize=(10, 2.8), sharey=True)
for ax, var, title in zip(
    axes,
    [T, G],
    ["(a) Ruspini partition (triangles)", "(b) Gaussian partition"],
    strict=True,
):
    var.plot(ax=ax, xlim=(10, 90), colors=PALETTE)
    ax.axvline(47, color="black", ls="--", lw=0.8)
    for _lab, mu in var.fuzzify(47.0).items():
        if mu > 0.01:
            ax.plot(47, mu, "o", color="black", ms=3)
            ax.annotate(
                f"{mu:.2f}",
                (47, mu),
                xytext=(4, 2),
                textcoords="offset points",
                fontsize=7,
            )
    ax.set_title(title, fontsize=9)
fig.tight_layout()

RESULTS = {
    "mf_fuzzify_cool": T.fuzzify(47.0)["cool"],
    "mf_fuzzify_warm": T.fuzzify(47.0)["warm"],
    "mf_ruspini_sum": float(
        T.membership(np.linspace(20, 80, 101)).sum(axis=1).max()
    ),
}
