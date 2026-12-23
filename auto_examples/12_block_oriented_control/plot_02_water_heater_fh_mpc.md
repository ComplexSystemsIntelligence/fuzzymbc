> The fuzzy Hammerstein model of Example 4.13 separates the static nonlinearity (heating power vs. control signal) from the linear dynamics.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_02_water_heater_fh_mpc.html

# Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)

The fuzzy Hammerstein model of Example 4.13 separates the static nonlinearity (heating power vs. control signal) from the linear dynamics. The GPC therefore runs on the intermediate variable $v=f(u)$ of the linear part — a QP — and the control signal follows from the exact inverse $u=f^{-1}(v)$. Input bounds become bounds on $v$; the rate constraint $|\Delta u|\le0.1$ is mapped iteratively (worst-case refinement of the bounds on $\Delta v$, book Section 5.8). A GPC with a linear ARX model of the same data is the benchmark: the gain of the heater changes threefold over the range of $u$, so one linear model is too aggressive in some regions and too slow in others. Simulated process (constant flow, 70 l/h).

Both controllers predict with one-step-ahead models, so the filtered model error is treated as a constant equation error and propagated through the linear dynamics (`disturbance="equation"`); a plain output offset would leave a steady-state error. The propagation amplifies measurement-to-measurement fluctuations of the error, so it is low-pass filtered (`filter_coef=0.8`).

![plot 02 water heater fh mpc](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_water_heater_fh_mpc_001.png)

```
FH-MPC       ISE =    804.8  max |du| = 0.100
linear GPC   ISE =   1030.5  max |du| = 0.100
constraint refinements per sample (FH-MPC): [410  47   4   1   4   0   1   1   0   0  12]

```

```Python
import numpy as np

from fuzzymbc import ARXModel, FuzzyHammerstein, make_regressors
from fuzzymbc.control import (
    [FuzzyHammersteinMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyHammersteinMPC.html#fuzzymbc.control.FuzzyHammersteinMPC),
    [LinearMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.LinearMPC.html#fuzzymbc.control.LinearMPC),
    [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop),
)
from fuzzymbc.datasets import [load_water_heater_fh](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_fh.html#fuzzymbc.datasets.load_water_heater_fh)
from fuzzymbc.plotting import [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)
from fuzzymbc.processes import [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)

data = [load_water_heater_fh](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_fh.html#fuzzymbc.datasets.load_water_heater_fh)()
u, y = data.u[50:], data.T_out[50:]
fh = FuzzyHammerstein(
    [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0, 0.2, 0.4, 0.6, 0.8, 1.0]),
    na=2,
    nb=2,
    nk=3,
    monotone="increasing",
    d_bounds=(10, 50),
).fit(u, y)
Phi, t, _ = make_regressors(y, u, na=2, nb=2, nk=3)
th = [np.linalg.lstsq](https://numpy.org/doc/stable/reference/generated/numpy.linalg.lstsq.html#numpy.linalg.lstsq)(
    [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([Phi, [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(len(Phi))]), t[:, 0], rcond=None
)[0]
arx = ARXModel(th[:2], th[2:4], th[4], nk=3)

r = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([16.0, 22.0, 30.0, 34.0, 26.0, 18.0], 80)
wh = [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)()
x0 = wh.steady_state_state([0.2])
# [snippet:fhmpc]
common = dict(
    hp1=3,
    hp2=15,
    hc=2,
    u_min=0.0,
    u_max=1.0,
    du_max=0.1,
    imc=True,
    disturbance="equation",
    filter_coef=0.8,
)
fhmpc = [FuzzyHammersteinMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyHammersteinMPC.html#fuzzymbc.control.FuzzyHammersteinMPC)(fh, lam=0.05, **common)
gpc = [LinearMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.LinearMPC.html#fuzzymbc.control.LinearMPC)(arx, lam=50.0, **common)
runs = [
    [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)([WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)(), ctrl, r, x0=x0, u0=[0.2], label=label)
    for ctrl, label in [(fhmpc, "FH-MPC"), (gpc, "linear GPC")]
]
# [/snippet:fhmpc]
for res in runs:
    du = [np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(np.abs([np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)(res.u[:, 0])))
    print(
        f"{res.label:12s} ISE = {res.ise[0] * wh.dt:8.1f}  max |du| = {du:.3f}"
    )
print(
    "constraint refinements per sample (FH-MPC):",
    [np.bincount](https://numpy.org/doc/stable/reference/generated/numpy.bincount.html#numpy.bincount)(fhmpc.info["refinements"]),
)
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    runs,
    output_names=["$T_{out}$ [°C]"],
    input_names=["u"],
    time_unit="s",
    u_limits=[0, 1],
)
axes[0].figure.tight_layout()
RESULTS = {"ex58_ise": [float(res.ise[0] * wh.dt) for res in runs]}

```

**Total running time of the script:** (0 minutes 3.214 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
