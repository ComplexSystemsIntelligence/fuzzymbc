> Mini-batch gradient descent with regularization, DropRule and AdaBound trains all parameters of a TSK model (centers, spreads, consequents) by analytic gradients.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/08_online_learning/plot_02_gradient_tsk.html

# Gradient-trained TSK models: MBGD-RDA (Wu et al. 2020)

Mini-batch gradient descent with regularization, DropRule and AdaBound trains all parameters of a TSK model (centers, spreads, consequents) by analytic gradients. It is compared with clustering-based and grid-based identification on the NARX model of the pH process. Gradient training optimizes the prediction of the whole model, so its rules are *globally* interpreted (`interpretation_=="global"`): for LPV-type controllers use the Taylor linearization.

![plot 02 gradient tsk](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_gradient_tsk_001.png)

```
MBGD-RDA, 6 rules        free-run RMSE 0.227
modified GG, 6 rules     free-run RMSE 0.196
grid 4 x 6, zero order   free-run RMSE 0.705
MBGD-RDA over five seeds: [0.2272 0.2389 0.2091 0.2269 0.1822]

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, GradientTSK, TSModel
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)

plant = [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
u_id = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(515, 525, 250), 10)
y_id = plant.simulate(u_id, x0=plant.steady_state_state([515.0]))[:, 0]
u_val = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3).uniform(515, 525, 125), 10)
y_val = plant.simulate(u_val, x0=plant.steady_state_state([515.0]))[:, 0]

class Scaled:
    """Standardize the regressors before a static model (gradient training needs comparable scales)."""

    def __init__(self, model):
        self.model = model

    def get_params(self, deep=False):
        return {"model": self.model}

    def set_params(self, **p):
        return self

    def fit(self, X, y):
        self.mu_, self.sd_ = X.mean(0), X.std(0)
        self.model.fit((X - self.mu_) / self.sd_, y)
        self.interpretation_ = self.model.interpretation_
        return self

    def predict(self, X):
        return self.model.predict(([np.atleast_2d](https://numpy.org/doc/stable/reference/generated/numpy.atleast_2d.html#numpy.atleast_2d)(X) - self.mu_) / self.sd_)

# [snippet:mbgd]
# mini-batch gradients with L2 regularization, DropRule and AdaBound
training = dict(epochs=200, batch_size=64, learning_rate=0.02)
robust = dict(l2=1e-3, drop_rule=0.25, random_state=0)
models = {
    "MBGD-RDA, 6 rules": Scaled(GradientTSK(n_rules=6, **training, **robust)),
    "modified GG, 6 rules": TSModel(
        antecedent="mgg", n_rules=6, random_state=0
    ),
    "grid 4 x 6, zero order": TSModel(n_sets=[4, 6], order=0),
}
res = {}
for name, est in models.items():
    narx = FuzzyNARX(est, na=1, nb=1).fit(u_id, y_id)
    ys = narx.simulate(u_val, y_val[:1], clip=True)
    res[name] = (ys, float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ys - y_val) ** 2))), narx)
    print(f"{name:24s} free-run RMSE {res[name][1]:.3f}")
# [/snippet:mbgd]

# gradient training depends on the random initialization and on the order
# of the mini-batches: repeat it with five seeds
seed_rmse = 
for seed in range(5):
    est = Scaled(
        GradientTSK(n_rules=6, **training, **{**robust, "random_state": seed})
    )
    narx = FuzzyNARX(est, na=1, nb=1).fit(u_id, y_id)
    ys = narx.simulate(u_val, y_val[:1], clip=True)
    seed_rmse.append(float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ys - y_val) ** 2))))
print("MBGD-RDA over five seeds:", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(seed_rmse, 4))

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    1, 2, figsize=(9.5, 3.2), gridspec_kw={"width_ratios": [1, 2]}
)
gtsk = res["MBGD-RDA, 6 rules"][2].model_.model
axes[0].semilogy(gtsk.loss_history_, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0])
axes[0].set_xlabel("epoch")
axes[0].set_ylabel("training MSE (one step)")
t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(u_val)) * 0.2
axes[1].plot(t, y_val, color="black", lw=1.0, label="process")
for j, (name, (ys, r, _)) in enumerate(res.items()):
    axes[1].plot(
        t,
        ys,
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
        lw=0.9,
        ls=["--", "-.", ":"][j],
        label=f"{name} ({r:.3f})",
    )
axes[1].set_xlabel("time [min]")
axes[1].set_ylabel("pH")
axes[1].legend(fontsize=7, frameon=False, loc="lower right")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[1], measured=False)
fig.tight_layout()
RESULTS = {f"mbgd_rmse_{i}": v[1] for i, v in enumerate(res.values())}
RESULTS.update(
    mbgd_seed_mean=float([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(seed_rmse)),
    mbgd_seed_std=float([np.std](https://numpy.org/doc/stable/reference/generated/numpy.std.html#numpy.std)(seed_rmse, ddof=1)),
    mbgd_seed_min=float([np.min](https://numpy.org/doc/stable/reference/generated/numpy.min.html#numpy.min)(seed_rmse)),
    mbgd_seed_max=float([np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(seed_rmse)),
)

```

**Total running time of the script:** (0 minutes 12.053 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
