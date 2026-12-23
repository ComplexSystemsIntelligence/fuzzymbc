> The 24-rule zero-order grid model of Example 3.1 is used in the predictive controller with instantaneous linearization (H_p1=1, H_p2=3, H_c=1, λ=0, input limits 514–525 l/min, the range of the identification data).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_02_ph_mpc.html

# Fuzzy model based predictive control of the pH process (book Example 5.4)

The 24-rule zero-order grid model of Example 3.1 is used in the predictive controller with instantaneous linearization ($H_{p1}=1$, $H_{p2}=3$, $H_c=1$, $\lambda=0$, input limits 514–525 l/min, the range of the identification data). Zero-order rules have no local linear models, so only the Taylor linearization can be used. A model with first-order consequents on the same grid is used in the linearized MPC and in the nonlinear MPC (Gauss–Newton SQP on the fuzzy model’s prediction). A discrete PI controller in velocity form (book eq. 5.31), whose gain and integral time are optimized for the IAE of this very task (Nelder–Mead on the closed-loop simulation) — a demanding benchmark — is the reference. Simulated process.

![plot 02 ph mpc](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_ph_mpc_001.png)

```
PI (K=3.43, Ti=0.27 min)         IAE =    3.54  ISE =    4.00
MPC, zero-order model            IAE =   25.96  ISE =    3.25
MPC, first-order model           IAE =    5.46  ISE =    1.31
NMPC, first-order model          IAE =    5.31  ISE =    1.02

```

```Python
import numpy as np
from scipy.optimize import [minimize](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html#scipy.optimize.minimize)

from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.control import [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC), [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController), [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)
from fuzzymbc.datasets import [load_ph_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification)
from fuzzymbc.plotting import [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)
from fuzzymbc.processes import [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)

data = [load_ph_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification)()
model = FuzzyNARX(TSModel(n_sets=[4, 6], order=0), na=1, nb=1).fit(
    data.f_naoh, data.ph
)
model1 = FuzzyNARX(TSModel(n_sets=[4, 6], order=1), na=1, nb=1).fit(
    data.f_naoh, data.ph
)
plant = [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)(u_min=512.0, u_max=525.0)
x0 = plant.steady_state_state([515.0])
r = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([7.0, 8.0, 9.5, 8.5, 10.0, 7.5], 400)

# [snippet:mpc]
settings = dict(
    hp1=1, hp2=3, hc=1, lam=0.0, imc=True, u_min=514.0, u_max=525.0
)
taylor = dict(linearization="taylor", free_response="nonlinear")
controllers = {
    "MPC, zero-order model": [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(model, **taylor, **settings),
    "MPC, first-order model": [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(model1, **taylor, **settings),
    "NMPC, first-order model": [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(model1, strategy="nmpc", **settings),
}
runs = {}
for name, ctrl in controllers.items():
    plant = [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)(u_min=512.0, u_max=525.0)
    runs[name] = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(plant, ctrl, r, x0=x0, label=name)
res_mpc, res_mpc1, res_nmpc = runs.values()
# [/snippet:mpc]

def pi_iae(p):
    K, Ti = [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(p)
    res = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
        [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)(u_min=512.0, u_max=525.0),
        [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController)(K, Ti, plant.dt, 512, 525),
        r,
        x0=x0,
    )
    return float(res.iae[0])

opt = [minimize](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html#scipy.optimize.minimize)(
    pi_iae,
    [np.log](https://numpy.org/doc/stable/reference/generated/numpy.log.html#numpy.log)([1.0, 2.0]),
    method="Nelder-Mead",
    options={"maxiter": 60, "xatol": 1e-2},
)
K, Ti = [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(opt.x)
res_pi = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
    [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)(u_min=512.0, u_max=525.0),
    [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController)(K, Ti, plant.dt, 512, 525),
    r,
    x0=x0,
    label=f"PI (K={K:.2f}, Ti={Ti:.2f} min)",
)
for res in (res_pi, res_mpc, res_mpc1, res_nmpc):
    print(
        f"{res.label:32s} IAE = {res.iae[0] * plant.dt:7.2f}  ISE = {res.ise[0] * plant.dt:7.2f}"
    )
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    [res_pi, res_mpc, res_nmpc],
    output_names=["pH"],
    input_names=["$F_{NaOH}$"],
    time_unit="min",
    u_limits=[514, 525],
)
axes[0].figure.tight_layout()
runs = (res_pi, res_mpc, res_mpc1, res_nmpc)
RESULTS = {
    "ex54_iae": [float(res.iae[0] * plant.dt) for res in runs],
    "ex54_ise": [float(res.ise[0] * plant.dt) for res in runs],
    "ex54_pi": [float(K), float(Ti)],
}

```

**Total running time of the script:** (1 minutes 52.854 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
