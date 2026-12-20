r"""
Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2)
===================================================================================

The first-order Hammerstein system :math:`y(k+1)=0.9y(k)+0.1f(u(k))`,
:math:`f(u)=3u^2-5u+6`, is modeled by a two-rule TS model with antecedents on
:math:`u(k)` (cores at :math:`u=1` and :math:`u=2`):

* **local** estimation (weighted LS per rule) returns local models that
  describe the behavior around the rule centers; read one by one (LPV
  interpretation) they give a meaningful gain, which approaches the true
  gain as the partition gets finer, but the interpolated steady state is
  biased between the rules;
* **global** estimation reproduces the system exactly — a two-rule TS model
  with triangular sets is quadratic in :math:`u` — but its rule consequents
  are not local linearizations: the gain read from the interpolated local
  models (LPV) is wrong, only the Taylor expansion of the whole model gives
  the true gain.

This is the central observation of Abonyi & Babuška (2000): only locally
estimated consequents may be used in an LPV-type controller. ``fuzzymbc``
records it in the ``interpretation_`` attribute of every model.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.analysis import operating_point_analysis
from fuzzymbc.plotting import PALETTE
from fuzzymbc.processes import HammersteinSystem

# [snippet:identify]
plant = HammersteinSystem()
rng = np.random.default_rng(0)
u = rng.uniform(1.0, 2.0, 1000)
y = plant.simulate(u)[:, 0]
ant = RuleAntecedent([Partition.ruspini([1.0, 2.0], name="u(k-1)")])
models = {}
for est in ("local", "global"):
    ts = TSModel(antecedent=ant, antecedent_features=[1], estimation=est)
    models[est] = FuzzyNARX(ts, na=1, nb=1).fit(u, y)
    print(est, "estimation:\n", models[est].model_.describe())
# local estimation with a finer partition:
# the local models approach the tangents
fine = TSModel(
    antecedent=RuleAntecedent(
        [Partition.uniform(1.0, 2.0, 6, name="u(k-1)")]
    ),
    antecedent_features=[1],
)
models["local, 6 rules"] = FuzzyNARX(fine, na=1, nb=1).fit(u, y)
# [/snippet:identify]

# interior points of a grid with step 0.025 (one-sided derivatives at
# the cores); the maximal errors refer to this grid
us = np.linspace(1.0, 2.0, 41)[1:-1]
tables = {est: operating_point_analysis(m, us) for est, m in models.items()}

fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
axes[0].plot(us, plant.static(us), color="black", lw=1.2, label="system")
axes[1].plot(us, 6 * us - 5, color="black", lw=1.2, label="system")
for j, est in enumerate(("local", "global", "local, 6 rules")):
    tab = tables[est]
    axes[0].plot(
        us,
        tab["y_s"],
        color=PALETTE[j],
        ls="--",
        label=f"{est} identification",
    )
    axes[1].plot(
        us,
        tab["gain_lpv"],
        color=PALETTE[j],
        ls="--",
        label=f"{est}, LPV gain",
    )
    if est == "global":
        axes[1].plot(
            us,
            tab["gain_taylor"],
            color=PALETTE[j],
            ls=":",
            label=f"{est}, Taylor gain",
        )
axes[0].set_xlabel("$u_s$")
axes[0].set_ylabel("$y_s$")
axes[0].set_title("(a) steady-state characteristic")
axes[1].set_xlabel("$u_s$")
axes[1].set_ylabel("$K_s$")
axes[1].set_title("(b) steady-state gain")
for ax in axes:
    ax.legend(fontsize=7, frameon=False)
fig.tight_layout()

err = {
    est: float(np.max(np.abs(tab["y_s"] - plant.static(us))))
    for est, tab in tables.items()
}
gerr = {
    (est, meth): float(
        np.max(np.abs(tables[est][f"gain_{meth}"] - (6 * us - 5)))
    )
    for est in tables
    for meth in ("lpv", "taylor")
}
print("max steady-state error:", err)
print("max gain error:", gerr)
RESULTS = {
    "ex32_ss_err_local": err["local"],
    "ex32_ss_err_global": err["global"],
    "ex32_gain_err_local_lpv": gerr[("local", "lpv")],
    "ex32_gain_err_global_lpv": gerr[("global", "lpv")],
    "ex32_gain_err_global_taylor": gerr[("global", "taylor")],
    "ex32_gain_err_local6_lpv": gerr[("local, 6 rules", "lpv")],
}
