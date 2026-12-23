> Continuing Example 3.2, the two-rule model of the Hammerstein system is identified with prior knowledge.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_02_hammerstein_prior.html

# Identification of a Hammerstein system with prior knowledge (book Example 4.2)

Continuing Example 3.2, the two-rule model of the Hammerstein system is identified with prior knowledge. Knowing that the process is of Hammerstein type, the autoregressive parameters of the two rules must be equal ($a^1=a^2$), and knowing that the process is stable with positive gain gives further linear constraints. The constrained global estimate is a quadratic program (`estimate_consequents()` with `arx_constraints()`). The constraints remove the physically meaningless degree of freedom of the global estimate: the local models of the constrained global fit share the dynamics, and the model keeps its exact steady state. A smooth blending of the two local linearizations (the “smoothing” of the book, MATLAB `polytsmooth.m`) is shown for reference.

![plot 02 hammerstein prior](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_hammerstein_prior_001.png)

```
global:
R1: if u(k-1) is low then y = 0.901 y(k-1) +0.104 u(k-1) +0.285
R2: if u(k-1) is high then y = 0.884 y(k-1) +0.389 u(k-1) +0.106
global + prior knowledge:
R1: if u(k-1) is low then y = 0.893 y(k-1) +0.0106 u(k-1) +0.427
R2: if u(k-1) is high then y = 0.893 y(k-1) +0.296 u(k-1) +0.247
local:
R1: if u(k-1) is low then y = 0.897 y(k-1) +0.347 u(k-1) +0.036
R2: if u(k-1) is high then y = 0.889 y(k-1) +0.458 u(k-1) -0.086
a1 of the two rules: {'global': [0.9012, 0.8842], 'global + prior knowledge': [0.8925, 0.8925], 'local': [0.897, 0.8889]}

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import (
    FuzzyNARX,
    Partition,
    RuleAntecedent,
    TSModel,
    arx_constraints,
)
from fuzzymbc.analysis import [operating_point_analysis](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.operating_point_analysis.html#fuzzymbc.analysis.operating_point_analysis)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)
from fuzzymbc.processes import [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)

plant = [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(1)
u = rng.uniform(1.0, 2.0, 600)
y = plant.simulate(u)[:, 0] + 0.02 * rng.standard_normal(
    600
)  # noisy measurements
ant = RuleAntecedent([Partition.ruspini([1.0, 2.0], name="u(k-1)")])

# [snippet:prior]
# layout of every rule: [a1, b1, c] for y(k) = a1 y(k-1) + b1 u(k-1) + c
prior = arx_constraints(
    n_rules=2, na=1, nb=1, stable="exact", hammerstein=True
)
cases = {
    "global": TSModel(
        antecedent=ant, antecedent_features=[1], estimation="global"
    ),
    "global + prior knowledge": TSModel(
        antecedent=ant,
        antecedent_features=[1],
        estimation="global",
        constraints=prior,
    ),
    "local": TSModel(
        antecedent=ant, antecedent_features=[1], estimation="local"
    ),
}
models = {
    name: FuzzyNARX(ts, na=1, nb=1).fit(u, y) for name, ts in cases.items()
}
for name, m in models.items():
    print(f"{name}:\n{m.model_.describe()}")
# [/snippet:prior]

us = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(1.0, 2.0, 41)[1:-1]
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(9, 3.4))
axes[0].plot(us, plant.static(us), color="black", lw=1.2, label="system")
axes[1].plot(us, 6 * us - 5, color="black", lw=1.2, label="system")
res = {}
for j, (name, m) in enumerate(models.items()):
    tab = [operating_point_analysis](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.operating_point_analysis.html#fuzzymbc.analysis.operating_point_analysis)(m, us)
    res[name] = tab
    axes[0].plot(us, tab["y_s"], color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], ls="--", label=name)
    axes[1].plot(
        us, tab["gain_lpv"], color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], ls="--", label=f"{name} (LPV)"
    )
# smoothing of the two local linearizations at u = 1 and u = 2 (book eq. 4.37)
t = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.0, 2.0])
al, bl = 6 * t - 5, plant.static(t) - (6 * t - 5) * t
l1, l2 = al[0] * us + bl[0], al[1] * us + bl[1]
gam = 0.5 * (
    abs((al[0] * t[0] + bl[0]) - (al[1] * t[0] + bl[1]))
    + abs((al[0] * t[1] + bl[0]) - (al[1] * t[1] + bl[1]))
)
smooth = l1 + (l2 - l1 + gam) ** 2 / (4 * gam)
axes[0].plot(
    us,
    smooth,
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[3],
    ls=":",
    label="smoothed local linearizations",
)
axes[0].set_xlabel("$u_s$")
axes[0].set_ylabel("$y_s$")
axes[1].set_xlabel("$u_s$")
axes[1].set_ylabel("$K_s$")
for ax in axes:
    ax.legend(fontsize=7, frameon=False)
fig.tight_layout()

a_rules = {
    name: m.model_.theta_[:, 0, 0].round(4).tolist()
    for name, m in models.items()
}
print("a1 of the two rules:", a_rules)
RESULTS = {
    "ex42_a_global": a_rules["global"],
    "ex42_a_prior": a_rules["global + prior knowledge"],
    "ex42_ss_err_prior": float(
        [np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(
            np.abs(res["global + prior knowledge"]["y_s"] - plant.static(us))
        )
    ),
}

```

**Total running time of the script:** (10 minutes 0.056 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
