> The pH of the neutralization CSTR of Appendix A.1 is a first-order system whose gain changes by orders of magnitude around the equivalence point.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_01_ph_zero_order.html

# Zero-order TS model of a pH process (book Example 3.1)

The pH of the neutralization CSTR of Appendix A.1 is a first-order system whose gain changes by orders of magnitude around the equivalence point. A grid-type zero-order TS model with 4 sets on $\mathrm{pH}(k)$ and 6 sets on $F_{NaOH}(k)$ (24 rules, book eq. 3.22),

$$
R_{i_1,i_2}:\ \text{if } \mathrm{pH}(k) \text{ is } A_{1,i_1} \text{ and }
F_{NaOH}(k) \text{ is } A_{2,i_2} \text{ then } \mathrm{pH}(k+1)=p_{i_1,i_2},
$$

is identified by least squares from the identification data of the book (sampling time 0.2 min). The model is validated in free run on a new data set simulated with [`PHProcess`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess). (The MATLAB file of the book used a 5 × 6 grid; the text and Example 5.4 use 4 × 6.)

- ![plot 01 ph zero order](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_ph_zero_order_001.png)- ![plot 01 ph zero order](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_ph_zero_order_002.png)```
one-step MSE on identification data: 0.0368; validation RMSE: one-step 0.236, free run 0.532

``````Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.datasets import [load_ph_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [plot_memberships](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_memberships.html#fuzzymbc.plotting.plot_memberships), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)

# [snippet:identify]
data = [load_ph_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification)()
X = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([data.ph, data.f_naoh])  # [pH(k), F(k)] -> pH(k+1)
static = TSModel(n_sets=[4, 6], order=0, feature_names=["pH(k)", "F(k)"]).fit(
    X, data.ph_next
)
one_step_mse = float([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((static.predict(X) - data.ph_next) ** 2))
model = FuzzyNARX.from_model(
    static, na=1, nb=1, nk=1, y_range=([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([6.8]), [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([10.7]))
)
# FuzzyNARX regressors are [y(k-1), u(k-1)] -> y(k):
# the same mapping, shifted by one sample
# [/snippet:identify]

# [snippet:validate]
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3)
u_val = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(515, 525, 125), 10)  # validation input, 250 min
plant = [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)()
y_val = plant.simulate(u_val, x0=plant.steady_state_state([515.0]))[:, 0]
y_sim = model.simulate(u_val, y_val[:1], clip=True)
y_one = model.predict(u_val, y_val)
rmse_free = float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((y_sim - y_val) ** 2)))
rmse_one = float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((y_one - y_val) ** 2)))
print(
    f"one-step MSE on identification data: {one_step_mse:.4f}; "
    f"validation RMSE: one-step {rmse_one:.3f}, "
    f"free run {rmse_free:.3f}"
)
# [/snippet:validate]

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(9, 2.6))
for j, ax in enumerate(axes):
    [plot_memberships](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_memberships.html#fuzzymbc.plotting.plot_memberships)(static.antecedent_.partitions[j], ax=ax, labels=False)
    ax.set_xlabel(["pH(k)", "$F_{NaOH}(k)$ [l/min]"][j])
fig.tight_layout()

t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(u_val)) * 0.2
fig2, axes2 = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(8, 4.4), sharex=True)
axes2[0].plot(t, y_val, color="black", lw=1.0, label="process")
axes2[0].plot(
    t,
    y_one,
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0],
    ls="--",
    lw=1.0,
    label="fuzzy model (one-step)",
)
axes2[0].plot(
    t, y_sim, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1], ls=":", lw=1.0, label="fuzzy model (free run)"
)
axes2[0].set_ylabel("pH")
axes2[0].legend(fontsize=8, frameon=False, loc="lower right")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes2[0], measured=False)
axes2[1].step(t, u_val, where="post", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1], lw=1.0)
axes2[1].set_ylabel("$F_{NaOH}$ [l/min]")
axes2[1].set_xlabel("time [min]")
fig2.tight_layout()

RESULTS = {
    "ex31_mse": one_step_mse,
    "ex31_rmse_free": rmse_free,
    "ex31_rmse_one": rmse_one,
}

```**Total running time of the script:** (0 minutes 0.994 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
