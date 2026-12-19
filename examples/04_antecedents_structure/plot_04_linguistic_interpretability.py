r"""
Keeping the linguistic meaning of tuned membership functions (book Example 4.7)
===============================================================================

When the cores of the fuzzy sets are tuned by nonlinear optimization, the
sets may swap order, merge or leave the domain, and the labels
*low* < *medium* < *high* lose their meaning. Ordering with a minimal
distinguishability distance, :math:`c_{j+1}-c_j\ge\delta`, and the domain
bounds are linear constraints on the cores, so they can be kept by
constrained optimization (book Section 4.4). A Ruspini partition with five
sets is tuned to model a saturating characteristic: the unconstrained
optimum makes two sets practically identical and moves the last core out of
the data range, the constrained optimum keeps five distinguishable,
meaningful sets at nearly the same error.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize

from fuzzymbc import Partition, RuleAntecedent, TSModel
from fuzzymbc.plotting import plot_memberships

rng = np.random.default_rng(0)
x = rng.uniform(0, 10, 300)
y = np.tanh(x - 3) + 0.05 * rng.standard_normal(300)
labels = ["very low", "low", "medium", "high", "very high"]


def fit(cores):
    order = np.argsort(
        cores
    )  # a partition needs sorted cores; unsorted = relabeled sets
    part = Partition.ruspini(
        np.sort(cores) + 1e-6 * np.arange(len(cores)),
        name="x",
        labels=[labels[i] for i in order],
    )
    m = TSModel(
        antecedent=RuleAntecedent([part]), order=1, estimation="global"
    ).fit(x[:, None], y)
    return m, float(np.mean((m.predict(x[:, None]) - y) ** 2))


c0 = np.array([0.5, 4.0, 4.5, 5.0, 9.5])
# [snippet:order]
free = minimize(
    lambda c: fit(c)[1], c0, method="Nelder-Mead", options={"maxiter": 3000}
)
delta = 1.0
A = np.diff(np.eye(5), axis=0)  # c_{j+1} - c_j >= delta, cores inside [0, 10]
ordered = minimize(
    lambda c: fit(c)[1],
    c0,
    method="SLSQP",
    bounds=[(0.0, 10.0)] * 5,
    constraints=[{"type": "ineq", "fun": lambda c: A @ c - delta}],
)
# [/snippet:order]
print("unconstrained cores:", free.x.round(2), "MSE", round(free.fun, 5))
print(
    "ordered cores:      ", ordered.x.round(2), "MSE", round(ordered.fun, 5)
)

fig, axes = plt.subplots(1, 2, figsize=(9, 2.8))
for ax, res, title in [
    (axes[0], free, "(a) unconstrained tuning"),
    (axes[1], ordered, "(b) ordered cores"),
]:
    m, mse = fit(res.x)
    plot_memberships(
        m.antecedent_.partitions[0], np.linspace(0, 12, 400), ax=ax
    )
    ax.axvspan(10, 12, color="#eeeeee", lw=0)
    ax.set_title(f"{title}, MSE {mse:.4f}", fontsize=9)
fig.tight_layout()
gap = float(np.min(np.diff(np.sort(free.x))))
print("smallest distance of unconstrained cores:", round(gap, 3))
RESULTS = {
    "ex47_min_gap": gap,
    "ex47_mse_free": float(free.fun),
    "ex47_mse_ordered": float(ordered.fun),
    "ex47_cores_free": free.x.round(2).tolist(),
    "ex47_cores_ordered": ordered.x.round(2).tolist(),
}
