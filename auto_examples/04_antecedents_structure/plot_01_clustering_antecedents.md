> Grid partitions grow exponentially with the number of scheduling variables. Clustering in the product space of regressors and output places the rules where the data are and gives every rule a local linear model at once (Babuška…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_01_clustering_antecedents.html

# Antecedents from product-space fuzzy clustering (book Section 4.4)

Grid partitions grow exponentially with the number of scheduling variables. Clustering in the product space of regressors and output places the rules where the data are and gives every rule a local linear model at once (Babuška 1998; Abonyi, Babuška & Szeifert 2002). `fuzzymbc` delegates the clustering to the companion package [fuzzyclust](https://github.com/ComplexSystemsIntelligence/fuzzyclust): Gustafson–Kessel (`"gk"`), Gath–Geva (`"gg"`) and the modified Gath–Geva algorithm (`"mgg"`), whose axis-parallel Gaussian clusters are the antecedent sets themselves (no projection error). A NARX model of the pH process ($n_a=n_b=1$) is identified with each and compared with the 4 × 6 grid of Example 3.1 by free-run simulation on validation data.

- ![plot 01 clustering antecedents](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_clustering_antecedents_001.png)- ![antecedent sets of the modified Gath–Geva model](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_clustering_antecedents_002.png)```
grid 4x6, zero order   rules = 24, free-run RMSE = 0.705
GK, 6 rules            rules =  6, free-run RMSE = 0.675
GG, 6 rules            rules =  6, free-run RMSE = 0.220
modified GG, 6 rules   rules =  6, free-run RMSE = 0.196

``````Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [plot_memberships](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_memberships.html#fuzzymbc.plotting.plot_memberships), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)

plant = [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
u_id = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(515, 525, 250), 10)
y_id = plant.simulate(u_id, x0=plant.steady_state_state([515.0]))[:, 0]
u_val = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3).uniform(515, 525, 125), 10)
y_val = plant.simulate(u_val, x0=plant.steady_state_state([515.0]))[:, 0]

# [snippet:cluster]
candidates = {
    "grid 4x6, zero order": TSModel(n_sets=[4, 6], order=0),
    "GK, 6 rules": TSModel(antecedent="gk", n_rules=6, random_state=0),
    "GG, 6 rules": TSModel(antecedent="gg", n_rules=6, random_state=0),
    "modified GG, 6 rules": TSModel(
        antecedent="mgg", n_rules=6, random_state=0
    ),
}
results = {}
for name, ts in candidates.items():
    m = FuzzyNARX(ts, na=1, nb=1, output_names=["pH"], input_names=["F"]).fit(
        u_id, y_id
    )
    y_sim = m.simulate(u_val, y_val[:1], clip=True)
    results[name] = (m, y_sim, float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((y_sim - y_val) ** 2))))
    print(
        f"{name:22s} rules = {m.model_.n_rules_:2d}, "
        f"free-run RMSE = {results[name][2]:.3f}"
    )
# [/snippet:cluster]

t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(u_val)) * plant.dt
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(8, 4.6), sharex=True)
axes[0].plot(t, y_val, color="black", lw=1.0, label="process")
for j, (name, (_, ys, r)) in enumerate(results.items()):
    axes[0].plot(
        t,
        ys,
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
        lw=0.9,
        ls=["--", "-.", ":", "-"][j],
        label=f"{name} ({r:.3f})",
    )
axes[0].set_ylabel("pH")
axes[0].legend(fontsize=7, frameon=False, loc="lower right")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[0], measured=False)
axes[1].step(t, u_val, where="post", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1], lw=0.9)
axes[1].set_ylabel("$F_{NaOH}$")
axes[1].set_xlabel("time [min]")
fig.tight_layout()

best = results["modified GG, 6 rules"][0].model_
fig2, axes2 = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(9, 2.6))
for j, ax in enumerate(axes2):
    [plot_memberships](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_memberships.html#fuzzymbc.plotting.plot_memberships)(best.antecedent_.partitions[j], ax=ax, labels=False)
    ax.set_xlabel(["pH(k-1)", "F(k-1)"][j])
fig2.suptitle("antecedent sets of the modified Gath–Geva model", fontsize=9)
fig2.tight_layout()
RESULTS = {f"ex_cl_rmse_{i}": v[2] for i, v in enumerate(results.values())}

```**Total running time of the script:** (0 minutes 4.355 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
