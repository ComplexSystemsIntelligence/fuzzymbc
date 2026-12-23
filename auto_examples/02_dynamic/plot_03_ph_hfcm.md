> The HFCM separates what is known from first principles: the steady-state characteristic (the titration curve, here 9 tabulated points interpolated by a zero-order TS model) and the residence-time distribution of the CSTR…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_03_ph_hfcm.html

# Hybrid fuzzy convolution model of the pH process (book Example 3.3)

The HFCM separates what is known from first principles: the steady-state characteristic (the titration curve, here 9 tabulated points interpolated by a zero-order TS model) and the residence-time distribution of the CSTR, $h_j\propto e^{-j\Delta t/\tau}$, $\tau=V/(F_{NaOH}+F_{HAC})$, a gain-independent first-order impulse response. No dynamic data are needed for its identification. The Wiener-type (parallel) prediction and the hybrid series-parallel prediction (with the measured output and the inverse of the static map) are compared with the process and with the zero-order TS model of Example 3.1.

![plot 03 ph hfcm](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_03_ph_hfcm_001.png)

```
RMSE HFCM Wiener (free run): 0.052
RMSE TS model (free run): 0.532
RMSE HFCM hybrid (one step): 0.082
RMSE TS model (one step): 0.236

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import HFCM, FirstOrderIRM, FuzzyNARX, TSModel
from fuzzymbc.datasets import [load_ph_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)

plant = [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)()
# [snippet:hfcm]
Fs = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [515, 517, 517.5, 518, 518.5, 519, 520, 522, 525.0]
)  # knots of the static map
pHs = plant.titration_curve(Fs)  # first-principles steady states
static = TSModel(antecedent=None, n_sets=1, order=0)
from fuzzymbc import Partition, RuleAntecedent  # noqa: E402

static = TSModel(
    antecedent=RuleAntecedent([Partition.ruspini(Fs, name="F")]), order=0
).fit(Fs[:, None], pHs)
irm = FirstOrderIRM(
    tau=lambda d: plant.V / (515.0 + plant.d0[0])
)  # residence time [min]
hfcm = HFCM(static, irm, n_irm=150, dt=plant.dt)
# [/snippet:hfcm]

rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3)
u = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(515, 525, 125), 10)
y = plant.simulate(u, x0=plant.steady_state_state([515.0]))[:, 0]
y_wiener = hfcm.simulate(u, u0=515.0)
y_hybrid = hfcm.predict_hybrid(u, y, u0=515.0)

data = [load_ph_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification)()
ts = TSModel(n_sets=[4, 6], order=0).fit(
    [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([data.ph, data.f_naoh]), data.ph_next
)
narx = FuzzyNARX.from_model(
    ts, na=1, nb=1, y_range=([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([6.8]), [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([10.7]))
)
y_ts = narx.simulate(u, y[:1], clip=True)
y_ts1 = narx.predict(u, y)

rm = {
    name: float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((p - y) ** 2)))
    for name, p in [
        ("HFCM Wiener (free run)", y_wiener),
        ("TS model (free run)", y_ts),
        ("HFCM hybrid (one step)", y_hybrid),
        ("TS model (one step)", y_ts1),
    ]
}
for k, v in rm.items():
    print(f"RMSE {k}: {v:.3f}")

t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(u)) * plant.dt
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(8, 4.8), sharex=True)
axes[0].plot(t, y, color="black", lw=1.0, label="process")
axes[0].plot(
    t,
    y_wiener,
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0],
    ls="--",
    lw=1.0,
    label="HFCM (Wiener, free run)",
)
axes[0].plot(
    t,
    y_ts,
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1],
    ls=":",
    lw=1.0,
    label="zero-order TS (free run)",
)
axes[0].set_ylabel("pH")
axes[0].legend(fontsize=8, frameon=False, loc="lower right")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[0], measured=False)
axes[1].plot(t, y - y_hybrid, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0], lw=0.8, label="HFCM hybrid")
axes[1].plot(t, y - y_ts1, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1], lw=0.8, ls=":", label="TS model")
axes[1].set_ylabel("one-step error")
axes[1].set_xlabel("time [min]")
axes[1].legend(fontsize=8, frameon=False)
fig.tight_layout()

RESULTS = {f"ex33_rmse_{i}": v for i, v in enumerate(rm.values())}

```

**Total running time of the script:** (0 minutes 3.142 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
