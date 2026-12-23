> The first-order Hammerstein system y(k+1)=0.9y(k)+0.1f(u(k)), f(u)=3u^2-5u+6, is modeled by a two-rule TS model with antecedents on u(k) (cores at u=1 and u=2):

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_02_hammerstein_local_global.html

# Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2)

The first-order Hammerstein system $y(k+1)=0.9y(k)+0.1f(u(k))$, $f(u)=3u^2-5u+6$, is modeled by a two-rule TS model with antecedents on $u(k)$ (cores at $u=1$ and $u=2$):

- **local** estimation (weighted LS per rule) returns local models that describe the behavior around the rule centers; read one by one (LPV interpretation) they give a meaningful gain, which approaches the true gain as the partition gets finer, but the interpolated steady state is biased between the rules;

- **global** estimation reproduces the system exactly — a two-rule TS model with triangular sets is quadratic in $u$ — but its rule consequents are not local linearizations: the gain read from the interpolated local models (LPV) is wrong, only the Taylor expansion of the whole model gives the true gain.

This is the central observation of Abonyi & Babuška (2000): only locally estimated consequents may be used in an LPV-type controller. `fuzzymbc` records it in the `interpretation_` attribute of every model.

![(a) steady-state characteristic, (b) steady-state gain](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_hammerstein_local_global_001.png)

```
local estimation:
 R1: if u(k-1) is low then y = 0.902 y(k-1) +0.344 u(k-1) +0.0145
R2: if u(k-1) is high then y = 0.902 y(k-1) +0.462 u(k-1) -0.163
global estimation:
 R1: if u(k-1) is low then y = 0.9 y(k-1) +0.071 u(k-1) +0.329
R2: if u(k-1) is high then y = 0.9 y(k-1) +0.371 u(k-1) +0.058
max steady-state error: {'local': 0.30318003020142115, 'global': 1.2693899265059372e-09, 'local, 6 rules': 0.020245993827572306}
max gain error: {('local', 'lpv'): 2.382653291100177, ('local', 'taylor'): 1.7987728016296582, ('global', 'lpv'): 3.215237493561189, ('global', 'taylor'): 7.166620186183081e-09, ('local, 6 rules', 'lpv'): 0.4386501983304001, ('local, 6 rules', 'taylor'): 0.6498210910928865}

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.analysis import [operating_point_analysis](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.operating_point_analysis.html#fuzzymbc.analysis.operating_point_analysis)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)
from fuzzymbc.processes import [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)

# [snippet:identify]
plant = [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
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
us = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(1.0, 2.0, 41)[1:-1]
tables = {est: [operating_point_analysis](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.operating_point_analysis.html#fuzzymbc.analysis.operating_point_analysis)(m, us) for est, m in models.items()}

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(9, 3.4))
axes[0].plot(us, plant.static(us), color="black", lw=1.2, label="system")
axes[1].plot(us, 6 * us - 5, color="black", lw=1.2, label="system")
for j, est in enumerate(("local", "global", "local, 6 rules")):
    tab = tables[est]
    axes[0].plot(
        us,
        tab["y_s"],
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
        ls="--",
        label=f"{est} identification",
    )
    axes[1].plot(
        us,
        tab["gain_lpv"],
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
        ls="--",
        label=f"{est}, LPV gain",
    )
    if est == "global":
        axes[1].plot(
            us,
            tab["gain_taylor"],
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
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
    est: float([np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(np.abs(tab["y_s"] - plant.static(us))))
    for est, tab in tables.items()
}
gerr = {
    (est, meth): float(
        [np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(np.abs(tables[est][f"gain_{meth}"] - (6 * us - 5)))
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

```

**Total running time of the script:** (10 minutes 10.980 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
