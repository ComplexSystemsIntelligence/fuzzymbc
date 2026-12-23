> The heating power is a static nonlinear function of the control signal, so the water heater (at constant flow) is a Hammerstein system.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/06_block_oriented/plot_02_water_heater_fh.html

# Fuzzy Hammerstein model of the water heater (book Examples 4.12–4.13)

The heating power is a static nonlinear function of the control signal, so the water heater (at constant flow) is a Hammerstein system. A fuzzy Hammerstein model with six triangular sets on $u$ and a second-order linear part ($n_a=n_b=2$, dead time of two samples) is identified from the book’s identification data (501 samples, 2 s, simulated by the original Simulink model). Prior knowledge: the steady-state characteristic increases with $u$ and lies in $[10, 50]$ °C — linear constraints on the singleton consequents $d_l$ (the constraint matrix of Example 4.12 is printed). Both identification algorithms of the book are compared: alternating optimization (QP in $d_l$) and RLS on the over-parameterized model followed by the projection onto the bilinear constraints. The identified static map is compared with the true steady states of the process.

![plot 02 water heater fh](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_water_heater_fh_001.png)

```
alternating (QP): a = [ 1.5109 -0.5442], b = [0.0166 0.0166]
   d = [14.83 15.26 20.67 29.13 34.36 34.92]
RLS + projection: a = [ 1.5109 -0.5442], b = [0.0166 0.0166]
   d = [14.83 15.26 20.67 29.13 34.36 34.92]
constraint matrix of the static part (G d <= h):
[[ 1. -1.  0.  0.  0.  0.]
 [ 0.  1. -1.  0.  0.  0.]
 [ 0.  0.  1. -1.  0.  0.]
 [ 0.  0.  0.  1. -1.  0.]
 [ 0.  0.  0.  0.  1. -1.]]
RMS error of the static map: {'alternating (QP)': 0.2888901152694525, 'RLS + projection': 0.2889045542653399}
free-run RMSE: {'alternating (QP)': 0.10524146197882708, 'RLS + projection': 0.10524366640970147}

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyHammerstein
from fuzzymbc.datasets import [load_water_heater_fh](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_fh.html#fuzzymbc.datasets.load_water_heater_fh)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)

data = [load_water_heater_fh](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_fh.html#fuzzymbc.datasets.load_water_heater_fh)()
u, y = data.u[50:], data.T_out[50:]
cores = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0, 0.2, 0.4, 0.6, 0.8, 1.0])
# [snippet:fh]
orders = dict(na=2, nb=2, nk=3)
# monotone static part with bounds on the steady-state values
qp = dict(method="alternating", monotone="increasing", d_bounds=(10, 50))
models = {
    "alternating (QP)": FuzzyHammerstein(cores, **orders, **qp),
    "RLS + projection": FuzzyHammerstein(
        cores, **orders, method="projection"
    ),
}
for name, m in models.items():
    m.fit(u, y)
    print(f"{name}: a = {m.a_.round(4)}, b = {m.b_.round(4)}")
    print(f"   d = {m.d_.round(2)}")
G = models["alternating (QP)"]._d_constraints().A
print("constraint matrix of the static part (G d <= h):")
print(G)
# [/snippet:fh]

wh = [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)()
ug = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(0, 1, 51)
true_ss = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([wh.steady_state([v])[0] for v in ug])
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(9, 3.2))
axes[0].plot(ug, true_ss, color="black", lw=1.2, label="process steady state")
for j, (name, m) in enumerate(models.items()):
    axes[0].plot(ug, m.static(ug), color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], ls="--", label=name)
    axes[0].plot(cores, m.d_, "o", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], ms=4)
axes[0].set_xlabel("u")
axes[0].set_ylabel("steady-state $T_{out}$ [°C]")
axes[0].legend(fontsize=7, frameon=False)
k = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(u)) * 2.0
sim = {name: m.simulate(u, y[:4]) for name, m in models.items()}
axes[1].plot(k, y, color="black", lw=1.0, label="process")
for j, (name, ys) in enumerate(sim.items()):
    axes[1].plot(k, ys, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], ls="--", lw=0.9, label=name)
axes[1].set_xlabel("time [s]")
axes[1].set_ylabel("$T_{out}$ [°C]")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[1], measured=False, loc="lower right")
fig.tight_layout()
ss_err = {
    name: float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((m.static(ug) - true_ss) ** 2)))
    for name, m in models.items()
}
fr = {
    name: float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ys - y) ** 2))) for name, ys in sim.items()
}
print("RMS error of the static map:", ss_err)
print("free-run RMSE:", fr)
RESULTS = {
    "ex413_ss_err": list(ss_err.values()),
    "ex413_free": list(fr.values()),
}

```

**Total running time of the script:** (0 minutes 0.249 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
