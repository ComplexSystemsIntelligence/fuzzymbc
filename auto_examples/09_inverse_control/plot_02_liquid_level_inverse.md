> The level h of the tank of Appendix A.4 is controlled by the inflow (0–15 units). The process is first order, so the fuzzy model is h(k)=f(h(k-1),F(k-1)) with a 5 × 5 grid of rules, identified by least squares from 2500 samples…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_02_liquid_level_inverse.html

# Inverse fuzzy model based control of a liquid level process (book Example 5.2)

The level $h$ of the tank of Appendix A.4 is controlled by the inflow (0–15 units). The process is first order, so the fuzzy model is $h(k)=f(h(k-1),F(k-1))$ with a 5 × 5 grid of rules, identified by least squares from 2500 samples of uniformly distributed inflow (sampling time 10 s; PRBS signals would not excite the nonlinearity). The book used zero-order rules; first-order (local linear) consequents describe the square-root nonlinearity with the same 25 rules much better (one-step $R^2$ 0.9999 instead of 0.977), which pays off in control. The inverse of the model is a nonlinear controller; in the IMC structure the filtered model error removes the steady-state offset. The task of the benchmark: set-point changes in the low (10–15 cm) and in the high (90–95 cm) region, where the process gain and time constant differ by a factor of three. A fixed PI controller tuned in the low region is shown for comparison. Simulated process.

![plot 02 liquid level inverse](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_liquid_level_inverse_001.png)

```
inverse fuzzy model (IMC)      ISE low = 57.2, high = 53.8
PI (tuned at 10 cm)            ISE low = 56.8, high = 57.9

```

```Python
import numpy as np

from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.control import (
    [InverseModelController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.InverseModelController.html#fuzzymbc.control.InverseModelController),
    [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController),
    [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop),
)
from fuzzymbc.plotting import [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)
from fuzzymbc.processes import [LiquidLevelTank](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html#fuzzymbc.processes.LiquidLevelTank)

tank = [LiquidLevelTank](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html#fuzzymbc.processes.LiquidLevelTank)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
u_id = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(0, 15, 500), 5)
y_id = tank.simulate(u_id, x0=[50.0])[:, 0]
# [snippet:inverse]
names = dict(output_names=["h"], input_names=["F"])
model = FuzzyNARX(TSModel(n_sets=[5, 5], order=1), na=1, nb=1, **names)
model.fit(u_id, y_id)
# set-point changes in the low and in the high region
r = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([10.0, 15.0, 10.0, 90.0, 95.0, 90.0], 60)
ctrl = [InverseModelController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.InverseModelController.html#fuzzymbc.control.InverseModelController)(
    model, reference_filter=0.2, error_filter=0.5, u_min=0, u_max=15
)
res_inv = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
    [LiquidLevelTank](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html#fuzzymbc.processes.LiquidLevelTank)(), ctrl, r, x0=[10.0], label="inverse fuzzy model (IMC)"
)
# [/snippet:inverse]
pi = [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController)(K=0.6, Ti=60.0, dt=tank.dt, u_min=0, u_max=15)
res_pi = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
    [LiquidLevelTank](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html#fuzzymbc.processes.LiquidLevelTank)(),
    pi,
    r,
    x0=[10.0],
    u0=[[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(10.0)],
    label="PI (tuned at 10 cm)",
)
seg = {
    "low region": slice(0, 180),
    "high region": slice(240, 360),
}  # the 10 -> 90 cm transition excluded
ise = {}
for res in (res_inv, res_pi):
    for name, sl in seg.items():
        ise[(res.label, name)] = float([np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(res.error[sl, 0] ** 2))
    print(
        f"{res.label:30s} ISE low = {ise[(res.label, 'low region')]:.1f}, high = {ise[(res.label, 'high region')]:.1f}"
    )
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    [res_inv, res_pi],
    output_names=["h [cm]"],
    input_names=["F"],
    time_unit="s",
    u_limits=[0, 15],
)
axes[0].figure.tight_layout()
RESULTS = {
    "ex52_ise_inv_low": ise[(res_inv.label, "low region")],
    "ex52_ise_inv_high": ise[(res_inv.label, "high region")],
    "ex52_ise_pi_low": ise[(res_pi.label, "low region")],
    "ex52_ise_pi_high": ise[(res_pi.label, "high region")],
}

```

**Total running time of the script:** (2 minutes 13.636 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
