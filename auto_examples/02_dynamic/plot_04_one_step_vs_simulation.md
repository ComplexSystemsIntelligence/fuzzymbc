> A discrete-time model can be used in two configurations. In the series-parallel configuration (one-step-ahead prediction, the NARX predictor) the past outputs in the regressor are the measured outputs of the process;

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_04_one_step_vs_simulation.html

# One-step-ahead prediction and free-run simulation

A discrete-time model can be used in two configurations. In the *series-parallel* configuration (one-step-ahead prediction, the NARX predictor) the past outputs in the regressor are the *measured* outputs of the process; in the *parallel* configuration (simulation, the NOE predictor) they are the model’s *own* previous predictions, so errors are fed back and can accumulate.

Least-squares identification minimizes the one-step-ahead error, but a model used for predictive control must forecast many steps ahead without measurements. The example compares a linear ARX model and a fuzzy NARX model of the Hammerstein system of the book in both configurations on validation data. In one-step-ahead prediction the two look almost equally good; in simulation only the fuzzy model follows the process.

![(a) one-step-ahead prediction (series-parallel), (b) free-run simulation (parallel)](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_04_one_step_vs_simulation_001.png)

```
{'osp_arx': 0.0259765803735351, 'osp_narx': 0.0013832807335712924, 'sim_arx': 0.1748042342707494, 'sim_narx': 0.009740248850951453}

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import ARXModel, FuzzyNARX, TSModel, make_regressors
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)

rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(4)
plant = [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)()
u_id = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(1, 2, 80), 8)
y_id = plant.simulate(u_id)[:, 0]
u_val = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(1, 2, 25), 12)
y_val = plant.simulate(u_val)[:, 0]

# [snippet:configs]
Phi, t, _ = make_regressors(
    y_id, u_id, na=1, nb=1
)  # [y(k-1), u(k-1)] -> y(k)
th = [np.linalg.lstsq](https://numpy.org/doc/stable/reference/generated/numpy.linalg.lstsq.html#numpy.linalg.lstsq)(
    [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([Phi, [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(len(Phi))]), t[:, 0], rcond=None
)[0]
arx = ARXModel([th[0]], [th[1]], th[2])
narx = FuzzyNARX(TSModel(n_sets=[3, 5]), na=1, nb=1).fit(u_id, y_id)

Pv, _, _ = make_regressors(y_val, u_val, na=1, nb=1)
one_step = {
    "ARX": [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[y_val[:1], Pv @ th[:2] + th[2]],  # uses the measured y(k-1)
    "fuzzy NARX": narx.predict(u_val, y_val),
}
simulation = {
    "ARX": arx.simulate(u_val, y0=y_val[:1]),  # uses its own previous output
    "fuzzy NARX": narx.simulate(u_val, y_val[:1]),
}
# [/snippet:configs]

rmse = {}
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(9, 5), sharex=True)
k = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(y_val))
for ax, (title, preds) in zip(
    axes,
    [
        ("(a) one-step-ahead prediction (series-parallel)", one_step),
        ("(b) free-run simulation (parallel)", simulation),
    ],
    strict=True,
):
    ax.plot(k, y_val, color="black", lw=1.2, label="process")
    for j, (name, p) in enumerate(preds.items()):
        p = [np.ravel](https://numpy.org/doc/stable/reference/generated/numpy.ravel.html#numpy.ravel)(p)[: len(y_val)]
        ax.plot(
            k,
            p,
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
            lw=1.1,
            ls="--" if j == 0 else "-",
            label=name,
        )
        rmse[(title[1], name)] = float(
            [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((p[1:] - y_val[1:]) ** 2))
        )
    ax.set_ylabel("y")
    ax.set_title(title, fontsize=9)
    ax.legend(fontsize=7, ncol=3)
axes[1].set_xlabel("k (samples)")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[0], measured=False)
fig.tight_layout()

RESULTS = {
    "osp_arx": rmse[("a", "ARX")],
    "osp_narx": rmse[("a", "fuzzy NARX")],
    "sim_arx": rmse[("b", "ARX")],
    "sim_narx": rmse[("b", "fuzzy NARX")],
}
print(RESULTS)

```

**Total running time of the script:** (0 minutes 0.293 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
