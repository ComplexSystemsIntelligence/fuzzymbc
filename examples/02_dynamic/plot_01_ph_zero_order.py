r"""
Zero-order TS model of a pH process (book Example 3.1)
======================================================

The pH of the neutralization CSTR of Appendix A.1 is a first-order system
whose gain changes by orders of magnitude around the equivalence point. A
grid-type zero-order TS model with 4 sets on :math:`\mathrm{pH}(k)` and 6
sets on :math:`F_{NaOH}(k)` (24 rules, book eq. 3.22),

.. math::
    R_{i_1,i_2}:\ \text{if } \mathrm{pH}(k) \text{ is } A_{1,i_1} \text{ and }
    F_{NaOH}(k) \text{ is } A_{2,i_2} \text{ then } \mathrm{pH}(k+1)=p_{i_1,i_2},

is identified by least squares from the identification data of the book
(sampling time 0.2 min). The model is validated in free run on a new data
set simulated with :class:`~fuzzymbc.processes.PHProcess`. (The MATLAB file
of the book used a 5 × 6 grid; the text and Example 5.4 use 4 × 6.)
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.datasets import load_ph_identification
from fuzzymbc.plotting import PALETTE, plot_memberships, tag_data_source
from fuzzymbc.processes import PHProcess

# [snippet:identify]
data = load_ph_identification()
X = np.column_stack([data.ph, data.f_naoh])  # [pH(k), F(k)] -> pH(k+1)
static = TSModel(n_sets=[4, 6], order=0, feature_names=["pH(k)", "F(k)"]).fit(
    X, data.ph_next
)
one_step_mse = float(np.mean((static.predict(X) - data.ph_next) ** 2))
model = FuzzyNARX.from_model(
    static, na=1, nb=1, nk=1, y_range=(np.array([6.8]), np.array([10.7]))
)
# FuzzyNARX regressors are [y(k-1), u(k-1)] -> y(k):
# the same mapping, shifted by one sample
# [/snippet:identify]

# [snippet:validate]
rng = np.random.default_rng(3)
u_val = np.repeat(rng.uniform(515, 525, 125), 10)  # validation input, 250 min
plant = PHProcess()
y_val = plant.simulate(u_val, x0=plant.steady_state_state([515.0]))[:, 0]
y_sim = model.simulate(u_val, y_val[:1], clip=True)
y_one = model.predict(u_val, y_val)
rmse_free = float(np.sqrt(np.mean((y_sim - y_val) ** 2)))
rmse_one = float(np.sqrt(np.mean((y_one - y_val) ** 2)))
print(
    f"one-step MSE on identification data: {one_step_mse:.4f}; "
    f"validation RMSE: one-step {rmse_one:.3f}, "
    f"free run {rmse_free:.3f}"
)
# [/snippet:validate]

fig, axes = plt.subplots(1, 2, figsize=(9, 2.6))
for j, ax in enumerate(axes):
    plot_memberships(static.antecedent_.partitions[j], ax=ax, labels=False)
    ax.set_xlabel(["pH(k)", "$F_{NaOH}(k)$ [l/min]"][j])
fig.tight_layout()

t = np.arange(len(u_val)) * 0.2
fig2, axes2 = plt.subplots(2, 1, figsize=(8, 4.4), sharex=True)
axes2[0].plot(t, y_val, color="black", lw=1.0, label="process")
axes2[0].plot(
    t,
    y_one,
    color=PALETTE[0],
    ls="--",
    lw=1.0,
    label="fuzzy model (one-step)",
)
axes2[0].plot(
    t, y_sim, color=PALETTE[1], ls=":", lw=1.0, label="fuzzy model (free run)"
)
axes2[0].set_ylabel("pH")
axes2[0].legend(fontsize=8, frameon=False, loc="lower right")
tag_data_source(axes2[0], measured=False)
axes2[1].step(t, u_val, where="post", color=PALETTE[1], lw=1.0)
axes2[1].set_ylabel("$F_{NaOH}$ [l/min]")
axes2[1].set_xlabel("time [min]")
fig2.tight_layout()

RESULTS = {
    "ex31_mse": one_step_mse,
    "ex31_rmse_free": rmse_free,
    "ex31_rmse_one": rmse_one,
}
