> The HFCM of Example 4.11 (static map from steady states, scheduled second-order IRM) is used in two controllers of the outlet temperature: the predictor–corrector controller (PCC, book Section 5.6), the closed-form H_p-step…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_01_water_heater_pcc_gpc.html

# Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)

The HFCM of Example 4.11 (static map from steady states, scheduled second-order IRM) is used in two controllers of the outlet temperature:

- the **predictor–corrector controller** (PCC, book Section 5.6), the closed-form $H_p$-step inverse of the hybrid HFCM prediction — no optimization at all;

- **GPC with the HFCM** (book Section 5.7): the step response at the current operating point, $K_s(u_s)\sum h_j$, gives the forced response, the hybrid HFCM prediction the free response; input bounds and a rate limit are handled by the QP.

A PI controller whose gain and integral time minimize the ISE of this very experiment (Nelder–Mead on the closed-loop simulation) is the benchmark. The flow rate steps from 70 to 55 l/h in the middle of the experiment (measured disturbance, used by the HFCM-based controllers through the scheduling of the IRM and the static map). Simulated process.

![plot 01 water heater pcc gpc](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_water_heater_pcc_gpc_001.png)

```
PCC-HFCM                 ISE =    448.4   TV(u) = 3.24
GPC-HFCM                 ISE =    386.9   TV(u) = 4.15
PI (K=0.098, Ti=25 s)    ISE =   1046.1   TV(u) = 4.82

```

```Python
import numpy as np
from scipy.optimize import [curve_fit](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.curve_fit.html#scipy.optimize.curve_fit)

from fuzzymbc import HFCM, GammaIRM, Partition, RuleAntecedent, TSModel
from fuzzymbc.control import (
    [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC),
    [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController),
    [PredictorCorrector](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PredictorCorrector.html#fuzzymbc.control.PredictorCorrector),
    [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop),
)
from fuzzymbc.datasets import [load_water_heater_steady_states](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_steady_states.html#fuzzymbc.datasets.load_water_heater_steady_states)
from fuzzymbc.dynamic import [fit_gamma_irm](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.fit_gamma_irm.html#fuzzymbc.dynamic.fit_gamma_irm)
from fuzzymbc.plotting import [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)
from fuzzymbc.processes import [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)

wh = [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)()
N = 100

def irm_at(F, us=0.45, du=0.05):
    d = [F, 11.8, 21.6]
    y = wh.simulate(
        [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(N + 1, us + du),
        d=[np.tile](https://numpy.org/doc/stable/reference/generated/numpy.tile.html#numpy.tile)(d, (N + 1, 1)),
        x0=wh.steady_state_state([us], d),
    )[:, 0]
    h = [np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)(y)
    return h / h.sum()

flows = [50.0, 60.0, 70.0, 80.0, 90.0]
p = [[fit_gamma_irm](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.fit_gamma_irm.html#fuzzymbc.dynamic.fit_gamma_irm)(irm_at(F), wh.dt) for F in flows]
(pa, pb), _ = [curve_fit](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.curve_fit.html#scipy.optimize.curve_fit)(
    lambda F, a, b: a * (F / 70.0) ** b, flows, p, p0=[0.06, 0.5]
)
st = [load_water_heater_steady_states](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_steady_states.html#fuzzymbc.datasets.load_water_heater_steady_states)()
UU, FF = [np.meshgrid](https://numpy.org/doc/stable/reference/generated/numpy.meshgrid.html#numpy.meshgrid)(st.u, st.F)
static = TSModel(
    antecedent=RuleAntecedent(
        [Partition.ruspini(st.u), Partition.ruspini(st.F)]
    ),
    order=0,
).fit([np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([UU.ravel(), FF.ravel()]), st.T_out.ravel())
hfcm = HFCM(
    static,
    GammaIRM(p=lambda d: pa * ([np.atleast_1d](https://numpy.org/doc/stable/reference/generated/numpy.atleast_1d.html#numpy.atleast_1d)(d)[0] / 70.0) ** pb),
    n_irm=N,
    dt=wh.dt,
)

T = 600
r = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([22.0, 28.0, 25.0, 31.0, 24.0, 27.0], 100)
F = [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[[np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(300, 70.0), [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(300, 55.0)]
D = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([F, [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(T, 11.8), [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(T, 21.6)])
x0 = wh.steady_state_state([0.4], D[0])

class _Flow:
    """Pass only the flow rate (first disturbance) to the HFCM-based controllers."""

    def __init__(self, ctrl):
        self.ctrl = ctrl
        self.preview = getattr(ctrl, "preview", 1)
        self.name = ctrl.name

    def reset(self, y0=None, u0=None):
        self.ctrl.reset(y0, u0)
        return self

    def step(self, rk, y, d=None):
        return self.ctrl.step(
            rk, y, None if d is None else [np.atleast_1d](https://numpy.org/doc/stable/reference/generated/numpy.atleast_1d.html#numpy.atleast_1d)(d)[:1]
        )

# [snippet:pcc_gpc]
limits = dict(u_min=0.0, u_max=1.0)
pcc = [PredictorCorrector](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PredictorCorrector.html#fuzzymbc.control.PredictorCorrector)(hfcm, hp=8, **limits)
gpc = [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(
    hfcm, hp1=1, hp2=15, hc=2, lam=50.0, imc=False, du_max=0.2, **limits
)
runs = 
for ctrl, label in [(pcc, "PCC-HFCM"), (gpc, "GPC-HFCM")]:
    # _Flow passes the measured flow rate to the controller
    runs.append(
        [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
            [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)(),
            _Flow(ctrl),
            r,
            disturbance=D,
            x0=x0,
            u0=[0.4],
            label=label,
        )
    )
# [/snippet:pcc_gpc]
from scipy.optimize import [minimize](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html#scipy.optimize.minimize)  # noqa: E402

def pi_ise(q):
    K, Ti = [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(q)
    res = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
        [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)(),
        [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController)(K, Ti, wh.dt, 0.0, 1.0),
        r,
        disturbance=D,
        x0=x0,
        u0=[0.4],
    )
    return float(res.ise[0])

opt = [minimize](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html#scipy.optimize.minimize)(
    pi_ise,
    [np.log](https://numpy.org/doc/stable/reference/generated/numpy.log.html#numpy.log)([0.05, 30.0]),
    method="Nelder-Mead",
    options={"maxiter": 80, "xatol": 1e-2},
)
K, Ti = [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(opt.x)
pi = [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController)(K=K, Ti=Ti, dt=wh.dt, u_min=0.0, u_max=1.0)
runs.append(
    [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
        [WaterHeater](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.WaterHeater.html#fuzzymbc.processes.WaterHeater)(),
        pi,
        r,
        disturbance=D,
        x0=x0,
        u0=[0.4],
        label=f"PI (K={K:.3f}, Ti={Ti:.0f} s)",
    )
)
for res in runs:
    print(
        f"{res.label:24s} ISE = {res.ise[0] * wh.dt:8.1f}   TV(u) = {res.total_variation[0]:.2f}"
    )
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    runs,
    output_names=["$T_{out}$ [°C]"],
    input_names=["u"],
    time_unit="s",
    u_limits=[0, 1],
)
axes[0].figure.tight_layout()
RESULTS = {
    "ex56_ise": [float(res.ise[0] * wh.dt) for res in runs],
    "ex56_tv": [float(res.total_variation[0]) for res in runs],
}

```

**Total running time of the script:** (0 minutes 8.548 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
