r"""
Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)
=============================================================================

The control-theoretic body of work on TS models that the 2003 book did not
cover: quadratic stability and parallel distributed compensation (PDC) by
linear matrix inequalities. A locally identified fuzzy NARX model of the
two-tank process (five rules on the level, second-order local models) is
realized in state space rule by rule — the states are past outputs and
inputs, all measured. The LMIs give

1. a common quadratic Lyapunov function of the open-loop local models
   (quadratic stability of the unforced fuzzy model), and
2. PDC gains :math:`\mathbf K_i` with a guaranteed decay rate
   :math:`\alpha=0.97` of the blended homogeneous closed loop (the gains of
   least norm that achieve it).

The PDC controller regulates the process (simulated) to a sequence of set
points through the model equilibrium. The LMIs certify the blended local
models only; the affine terms of the rules and the input saturation are
outside the guarantee, which the simulation checks. A fuzzy MPC with the same
model is shown for comparison: the LMI design guarantees stability, the
predictive controller handles constraints and performance.
Requires ``cvxpy`` (``pip install fuzzymbc[lmi]``).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.analysis import common_lyapunov, pdc_gains
from fuzzymbc.control import (
    PDCController,
    rule_state_space,
    simulate_closed_loop,
)
from fuzzymbc.plotting import PALETTE, plot_closed_loop
from fuzzymbc.processes import TwoTankSystem

plant = TwoTankSystem(dt=10.0)
rng = np.random.default_rng(0)
u = np.repeat(rng.uniform(4, 16, 150), 6)
y = plant.simulate(u)[:, 0]
ant = RuleAntecedent(
    [Partition.ruspini(np.linspace(5, 60, 5), name="h2(k-1)")]
)
model = FuzzyNARX(
    TSModel(antecedent=ant, antecedent_features=[0], estimation="local"),
    na=2,
    nb=1,
).fit(u, y)

# [snippet:lmi]
ss = rule_state_space(model)  # (F_i, G_i, H, f_i) per rule
F_list = [s[0] for s in ss]
G_list = [s[1] for s in ss]
P_open = common_lyapunov(F_list)
print("open-loop quadratic stability:", P_open is not None)
# least-norm PDC gains with the decay rate 0.97
K, P = pdc_gains(F_list, G_list, decay=0.97)
print("PDC gains:\n", np.round(K[:, 0, :], 3))
rho = lambda M: np.max(np.abs(np.linalg.eigvals(M)))
radii = [rho(F - G @ Ki) for F, G, Ki in zip(F_list, G_list, K)]
print("spectral radius of the local closed loops:", np.round(radii, 3))
# [/snippet:lmi]

r = np.repeat([15.0, 25.0, 40.0, 30.0, 20.0], 60)
pdc = PDCController(model, K, u_min=0.0, u_max=20.0)
res = simulate_closed_loop(
    TwoTankSystem(dt=10.0),
    pdc,
    r,
    x0=plant.steady_state_state([7.0]),
    u0=[7.0],
    label="PDC",
)
from fuzzymbc.control import FuzzyMPC  # noqa: E402

mpc = FuzzyMPC(model, hp1=1, hp2=12, hc=2, lam=0.5, u_min=0.0, u_max=20.0)
res_mpc = simulate_closed_loop(
    TwoTankSystem(dt=10.0),
    mpc,
    r,
    x0=plant.steady_state_state([7.0]),
    u0=[7.0],
    label="fuzzy MPC",
)
print(f"PDC: ISE = {res.ise[0]:.1f}; fuzzy MPC: ISE = {res_mpc.ise[0]:.1f}")
axes = plot_closed_loop(
    [res, res_mpc],
    output_names=["$h_2$ [%]"],
    input_names=["F"],
    time_unit="s",
    u_limits=[0, 20],
)
axes[0].figure.tight_layout()

fig, ax = plt.subplots(figsize=(4.5, 4))
th = np.linspace(0, 2 * np.pi, 200)
ax.plot(np.cos(th), np.sin(th), color="#999999", lw=0.8)
ax.plot(0.9 * np.cos(th), 0.9 * np.sin(th), color="#999999", lw=0.8, ls=":")
for j, (F, G, Ki) in enumerate(zip(F_list, G_list, K)):
    ev_o = np.linalg.eigvals(F)
    ev_c = np.linalg.eigvals(F - G @ Ki)
    ax.plot(ev_o.real, ev_o.imag, "x", color=PALETTE[j])
    ax.plot(ev_c.real, ev_c.imag, "o", color=PALETTE[j], mfc="none")
ax.set_aspect("equal")
ax.set_xlabel("Re")
ax.set_ylabel("Im")
ax.set_title("local poles: open loop (x), PDC (o)", fontsize=9)
fig.tight_layout()
RESULTS = {
    "pdc_open_stable": P_open is not None,
    "pdc_ise": float(res.ise[0]),
    "pdc_mpc_ise": float(res_mpc.ise[0]),
    "pdc_radii": np.round(radii, 4).tolist(),
}
