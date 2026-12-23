r"""
Fuzzy Hammerstein model of the water heater (book Examples 4.12–4.13)
=====================================================================

The heating power is a static nonlinear function of the control signal, so
the water heater (at constant flow) is a Hammerstein system. A fuzzy
Hammerstein model with six triangular sets on :math:`u` and a second-order
linear part (:math:`n_a=n_b=2`, dead time of two samples) is identified from
the book's identification data (501 samples, 2 s, simulated by the original
Simulink model). Prior knowledge: the steady-state characteristic increases
with :math:`u` and lies in :math:`[10, 50]` °C — linear constraints on the
singleton consequents :math:`d_l` (the constraint matrix of Example 4.12 is
printed). Both identification algorithms of the book are compared:
alternating optimization (QP in :math:`d_l`) and RLS on the
over-parameterized model followed by the projection onto the bilinear
constraints. The identified static map is compared with the true steady
states of the process.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyHammerstein
from fuzzymbc.datasets import load_water_heater_fh
from fuzzymbc.plotting import PALETTE, tag_data_source
from fuzzymbc.processes import WaterHeater

data = load_water_heater_fh()
u, y = data.u[50:], data.T_out[50:]
cores = np.array([0, 0.2, 0.4, 0.6, 0.8, 1.0])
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

wh = WaterHeater()
ug = np.linspace(0, 1, 51)
true_ss = np.array([wh.steady_state([v])[0] for v in ug])
fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
axes[0].plot(ug, true_ss, color="black", lw=1.2, label="process steady state")
for j, (name, m) in enumerate(models.items()):
    axes[0].plot(ug, m.static(ug), color=PALETTE[j], ls="--", label=name)
    axes[0].plot(cores, m.d_, "o", color=PALETTE[j], ms=4)
axes[0].set_xlabel("u")
axes[0].set_ylabel("steady-state $T_{out}$ [°C]")
axes[0].legend(fontsize=7, frameon=False)
k = np.arange(len(u)) * 2.0
sim = {name: m.simulate(u, y[:4]) for name, m in models.items()}
axes[1].plot(k, y, color="black", lw=1.0, label="process")
for j, (name, ys) in enumerate(sim.items()):
    axes[1].plot(k, ys, color=PALETTE[j], ls="--", lw=0.9, label=name)
axes[1].set_xlabel("time [s]")
axes[1].set_ylabel("$T_{out}$ [°C]")
tag_data_source(axes[1], measured=False, loc="lower right")
fig.tight_layout()
ss_err = {
    name: float(np.sqrt(np.mean((m.static(ug) - true_ss) ** 2)))
    for name, m in models.items()
}
fr = {
    name: float(np.sqrt(np.mean((ys - y) ** 2))) for name, ys in sim.items()
}
print("RMS error of the static map:", ss_err)
print("free-run RMSE:", fr)
RESULTS = {
    "ex413_ss_err": list(ss_err.values()),
    "ex413_free": list(fr.values()),
}
