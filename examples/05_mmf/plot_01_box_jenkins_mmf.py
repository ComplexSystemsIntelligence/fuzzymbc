r"""
Step-wise construction of an MMF model: Box–Jenkins furnace (book Example 4.9)
==============================================================================

The first-order model :math:`y(k+1)=f(u(k-2),y(k))` of the gas furnace is
built by the step-wise rule construction algorithm of the MMF model: start
from a coarse Delaunay partition of the input space and insert a new node
at the error-weighted center of the simplex with the largest squared error.
The mean squared error and the Bayesian information criterion are recorded
after every insertion; the BIC chooses the number of rules. Every simplex
is an exact local linear model, so the model is transparent although its
membership functions are multivariate. Data: measured.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import MMFModel
from fuzzymbc.datasets import load_box_jenkins
from fuzzymbc.plotting import PALETTE, plot_mmf_partition, tag_data_source

bj = load_box_jenkins()
nd = 3
X = np.column_stack([bj.u[: 296 - nd], bj.y[nd - 1 : 295]])  # [u(k-2), y(k)]
y = bj.y[nd:296]
# [snippet:build]
mmf = MMFModel(n_nodes=30).fit(X, y)
h = mmf.history_
best = int(h["n_nodes"][np.argmin(h["ic"])])
model = MMFModel(n_nodes=best).fit(X, y)
mse = float(np.mean((model.predict(X) - y) ** 2))
print(f"BIC optimum: {best} nodes, MSE = {mse:.4f}")
# [/snippet:build]

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
axes[0].plot(h["n_nodes"], h["mse"], "o-", color=PALETTE[0], ms=3)
axes[0].set_xlabel("number of nodes (rules)")
axes[0].set_ylabel("MSE")
ax2 = axes[0].twinx()
ax2.plot(h["n_nodes"], h["ic"], "s--", color=PALETTE[1], ms=3)
ax2.set_ylabel("BIC", color=PALETTE[1])
axes[0].axvline(best, color="#999999", lw=0.8)
plot_mmf_partition(model, ax=axes[1], data=X, xlabel="u(k-2)", ylabel="y(k)")
tag_data_source(axes[1], measured=True)
fig.tight_layout()

t = np.arange(len(y)) * 9 / 60
fig2, ax = plt.subplots(figsize=(8, 2.6))
ax.plot(t, y, color="black", lw=1.0, label="measured")
ax.plot(
    t,
    model.predict(X),
    color=PALETTE[0],
    ls="--",
    lw=1.0,
    label="MMF model (one step ahead)",
)
ax.set_xlabel("time [min]")
ax.set_ylabel("CO$_2$ [%]")
ax.legend(fontsize=8, frameon=False)
fig2.tight_layout()
RESULTS = {"ex49_best_nodes": best, "ex49_mse": mse}
