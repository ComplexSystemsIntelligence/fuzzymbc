> The control-theoretic body of work on TS models that the 2003 book did not cover: quadratic stability and parallel distributed compensation (PDC) by linear matrix inequalities.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/14_stability_pdc/plot_01_pdc_design.html

# Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)

The control-theoretic body of work on TS models that the 2003 book did not cover: quadratic stability and parallel distributed compensation (PDC) by linear matrix inequalities. A locally identified fuzzy NARX model of the two-tank process (five rules on the level, second-order local models) is realized in state space rule by rule — the states are past outputs and inputs, all measured. The LMIs give

1. a common quadratic Lyapunov function of the open-loop local models (quadratic stability of the unforced fuzzy model), and

2. PDC gains $\mathbf K_i$ with a guaranteed decay rate $\alpha=0.97$ of the blended homogeneous closed loop (the gains of least norm that achieve it).

The PDC controller regulates the process (simulated) to a sequence of set points through the model equilibrium. The LMIs certify the blended local models only; the affine terms of the rules and the input saturation are outside the guarantee, which the simulation checks. A fuzzy MPC with the same model is shown for comparison: the LMI design guarantees stability, the predictive controller handles constraints and performance. Requires `cvxpy` (`pipinstallfuzzymbc[lmi]`).

- ![plot 01 pdc design](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_pdc_design_001.png)- ![local poles: open loop (x), PDC (o)](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_pdc_design_002.png)```
samples per rule: [48, 650, 827, 216, 0]
open-loop quadratic stability: True
certificate: True worst eig -8.26e-09
PDC gains:
 [[ 14.731 -11.598]
 [ 18.182 -14.333]
 [ 21.179 -16.73 ]
 [ 25.401 -20.146]
 [ 25.401 -20.146]]
spectral radius of the local closed loops: [0.788 0.794 0.797 0.792]
PDC: ISE = 3739.6; fuzzy MPC: ISE = 730.9

``````Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.analysis import [common_lyapunov](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.common_lyapunov.html#fuzzymbc.analysis.common_lyapunov), [pdc_gains](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_gains.html#fuzzymbc.analysis.pdc_gains)
from fuzzymbc.control import (
    [PDCController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PDCController.html#fuzzymbc.control.PDCController),
    [rule_state_space](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.rule_state_space.html#fuzzymbc.control.rule_state_space),
    [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop),
)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)
from fuzzymbc.processes import [TwoTankSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html#fuzzymbc.processes.TwoTankSystem)

plant = [TwoTankSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html#fuzzymbc.processes.TwoTankSystem)(dt=10.0)
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
u = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(4, 16, 150), 6)
y = plant.simulate(u)[:, 0]
ant = RuleAntecedent(
    [Partition.ruspini([np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(5, 60, 5), name="h2(k-1)")]
)
model = FuzzyNARX(
    TSModel(antecedent=ant, antecedent_features=[0], estimation="local"),
    na=2,
    nb=1,
).fit(u, y)

# [snippet:lmi]
ss = [rule_state_space](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.rule_state_space.html#fuzzymbc.control.rule_state_space)(model)  # (F_i, G_i, H, f_i) per rule
F_list = [s[0] for s in ss]
G_list = [s[1] for s in ss]
# rules that the identification data never activated carry no
# information: they are left out of the LMIs
Phi = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([y[1:-1], y[:-2], u[1:-1]])
w = model.model_.firing_strengths(Phi, normalize=True)
support = (w > 0.05).sum(axis=0)
active = [np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)(support > 0)
print("samples per rule:", support.tolist())
P_open = [common_lyapunov](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.common_lyapunov.html#fuzzymbc.analysis.common_lyapunov)([F_list[i] for i in active])
print("open-loop quadratic stability:", P_open is not None)
# PDC gains with the decay rate 0.8, checked a posteriori
Ka, P, info = [pdc_gains](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_gains.html#fuzzymbc.analysis.pdc_gains)(
    [F_list[i] for i in active],
    [G_list[i] for i in active],
    decay=0.8,
    return_info=True,
)
print("certificate:", info["ok"], f"worst eig {info['worst']:.2e}")
# an inactive rule borrows the gain of its nearest active neighbour
K = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([Ka[[np.argmin](https://numpy.org/doc/stable/reference/generated/numpy.argmin.html#numpy.argmin)(np.abs(active - i))] for i in range(len(ss))])
print("PDC gains:\n", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(K[:, 0, :], 3))
rho = lambda M: [np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(np.abs([np.linalg.eigvals](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigvals.html#numpy.linalg.eigvals)(M)))
radii = [rho(F_list[i] - G_list[i] @ K[i]) for i in active]
print("spectral radius of the local closed loops:", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(radii, 3))
# [/snippet:lmi]

r = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([15.0, 25.0, 40.0, 30.0, 20.0], 60)
pdc = [PDCController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PDCController.html#fuzzymbc.control.PDCController)(model, K, u_min=0.0, u_max=20.0)
res = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
    [TwoTankSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html#fuzzymbc.processes.TwoTankSystem)(dt=10.0),
    pdc,
    r,
    x0=plant.steady_state_state([7.0]),
    u0=[7.0],
    label="PDC",
)
from fuzzymbc.control import [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)  # noqa: E402

mpc = [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(model, hp1=1, hp2=12, hc=2, lam=0.5, u_min=0.0, u_max=20.0)
res_mpc = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
    [TwoTankSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html#fuzzymbc.processes.TwoTankSystem)(dt=10.0),
    mpc,
    r,
    x0=plant.steady_state_state([7.0]),
    u0=[7.0],
    label="fuzzy MPC",
)
print(f"PDC: ISE = {res.ise[0]:.1f}; fuzzy MPC: ISE = {res_mpc.ise[0]:.1f}")
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    [res, res_mpc],
    output_names=["$h_2$ [%]"],
    input_names=["F"],
    time_unit="s",
    u_limits=[0, 20],
)
axes[0].figure.tight_layout()

fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(4.5, 4))
th = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(0, 2 * [np.pi](https://numpy.org/doc/stable/reference/constants.html#numpy.pi), 200)
ax.plot([np.cos](https://numpy.org/doc/stable/reference/generated/numpy.cos.html#numpy.cos)(th), [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(th), color="#999999", lw=0.8)
ax.plot(0.9 * [np.cos](https://numpy.org/doc/stable/reference/generated/numpy.cos.html#numpy.cos)(th), 0.9 * [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(th), color="#999999", lw=0.8, ls=":")
for j in active:
    F, G, Ki = F_list[j], G_list[j], K[j]
    ev_o = [np.linalg.eigvals](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigvals.html#numpy.linalg.eigvals)(F)
    ev_c = [np.linalg.eigvals](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigvals.html#numpy.linalg.eigvals)(F - G @ Ki)
    ax.plot(ev_o.real, ev_o.imag, "x", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j])
    ax.plot(ev_c.real, ev_c.imag, "o", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], mfc="none")
ax.set_aspect("equal")
ax.set_xlabel("Re")
ax.set_ylabel("Im")
ax.set_title("local poles: open loop (x), PDC (o)", fontsize=9)
fig.tight_layout()
RESULTS = {
    "pdc_open_stable": P_open is not None,
    "pdc_ise": float(res.ise[0]),
    "pdc_mpc_ise": float(res_mpc.ise[0]),
    "pdc_radii": [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(radii, 4).tolist(),
    "pdc_support": support.tolist(),
    "pdc_n_active": int(len(active)),
    "pdc_cert_worst": float(info["worst"]),
    "pdc_cert_tol": float(info["tolerance"]),
    "pdc_P_cond": int(round(info["P_condition"])),
    "pdc_radius_min": float([np.min](https://numpy.org/doc/stable/reference/generated/numpy.min.html#numpy.min)(radii)),
    "pdc_radius_max": float([np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(radii)),
}

```**Total running time of the script:** (1 minutes 7.104 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
