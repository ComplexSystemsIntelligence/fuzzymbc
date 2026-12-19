r"""
Fuzzy model based predictive control of the pH process (book Example 5.4)
=========================================================================

The 24-rule zero-order grid model of Example 3.1 is used in the predictive
controller with instantaneous linearization (:math:`H_{p1}=1`,
:math:`H_{p2}=3`, :math:`H_c=1`, :math:`\lambda=0`, input limits 514–525
l/min, the range of the identification data). Zero-order rules have no
local linear models, so only the Taylor linearization can be used. A model
with first-order consequents on the same grid is used in the linearized MPC
and in the nonlinear MPC (Gauss–Newton SQP on the fuzzy model's
prediction). A discrete PI controller in velocity form (book eq. 5.31),
whose gain and integral time are optimized for the IAE of this very task
(Nelder–Mead on the closed-loop simulation) — a demanding benchmark — is
the reference. Simulated process.
"""

# %%
import numpy as np
from scipy.optimize import minimize

from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.control import FuzzyMPC, PIController, simulate_closed_loop
from fuzzymbc.datasets import load_ph_identification
from fuzzymbc.plotting import plot_closed_loop
from fuzzymbc.processes import PHProcess

data = load_ph_identification()
model = FuzzyNARX(TSModel(n_sets=[4, 6], order=0), na=1, nb=1).fit(data.f_naoh, data.ph)
model1 = FuzzyNARX(TSModel(n_sets=[4, 6], order=1), na=1, nb=1).fit(data.f_naoh, data.ph)
plant = PHProcess(u_min=512.0, u_max=525.0)
x0 = plant.steady_state_state([515.0])
r = np.repeat([7.0, 8.0, 9.5, 8.5, 10.0, 7.5], 400)

# [snippet:mpc]
settings = dict(hp1=1, hp2=3, hc=1, lam=0.0, imc=True, u_min=514.0, u_max=525.0)
mpc = FuzzyMPC(model, linearization="taylor", free_response="nonlinear", **settings)
res_mpc = simulate_closed_loop(PHProcess(u_min=512.0, u_max=525.0), mpc, r, x0=x0, label="MPC, zero-order model")
mpc1 = FuzzyMPC(model1, linearization="taylor", free_response="nonlinear", **settings)
res_mpc1 = simulate_closed_loop(PHProcess(u_min=512.0, u_max=525.0), mpc1, r, x0=x0, label="MPC, first-order model")
nmpc = FuzzyMPC(model1, strategy="nmpc", **settings)
res_nmpc = simulate_closed_loop(PHProcess(u_min=512.0, u_max=525.0), nmpc, r, x0=x0, label="NMPC, first-order model")
# [/snippet:mpc]


def pi_iae(p):
    K, Ti = np.exp(p)
    res = simulate_closed_loop(PHProcess(u_min=512.0, u_max=525.0), PIController(K, Ti, plant.dt, 512, 525), r,
                               x0=x0)
    return float(res.iae[0])


opt = minimize(pi_iae, np.log([1.0, 2.0]), method="Nelder-Mead", options={"maxiter": 60, "xatol": 1e-2})
K, Ti = np.exp(opt.x)
res_pi = simulate_closed_loop(PHProcess(u_min=512.0, u_max=525.0), PIController(K, Ti, plant.dt, 512, 525), r,
                              x0=x0, label=f"PI (K={K:.2f}, Ti={Ti:.2f} min)")
for res in (res_pi, res_mpc, res_mpc1, res_nmpc):
    print(f"{res.label:32s} IAE = {res.iae[0] * plant.dt:7.2f}  ISE = {res.ise[0] * plant.dt:7.2f}")
axes = plot_closed_loop([res_pi, res_mpc, res_nmpc], output_names=["pH"], input_names=["$F_{NaOH}$"],
                        time_unit="min", u_limits=[514, 525])
axes[0].figure.tight_layout()
runs = (res_pi, res_mpc, res_mpc1, res_nmpc)
RESULTS = {"ex54_iae": [float(res.iae[0] * plant.dt) for res in runs],
           "ex54_ise": [float(res.ise[0] * plant.dt) for res in runs], "ex54_pi": [float(K), float(Ti)]}
