r"""
Operating points, local linear models, poles and gains
======================================================

The liquid level tank :math:`A\,\dot h=F-c\sqrt h` is a nonlinear system whose
local dynamics change with the level. Linearizing at the steady state
:math:`(F_s,h_s)`, :math:`F_s=c\sqrt{h_s}`, gives a first-order system with

.. math::
    K(h_s)=\frac{2\sqrt{h_s}}{c},\qquad T(h_s)=\frac{2A\sqrt{h_s}}{c},
    \qquad p(h_s)=e^{-T_s/T(h_s)}

(static gain, time constant and the pole of the sampled local model): the
higher the level, the larger the gain and the slower the response.

A first-order fuzzy NARX model :math:`h(k+1)=f(h(k),F(k))` with the level as
scheduling variable is identified from simulated data, and its local ARX
models (:meth:`~fuzzymbc.FuzzyNARX.local_arx_at`) are compared with the
analytic linearization: (a) steady-state characteristic, (b) static gain,
(c) pole, (d) normalized step responses at three operating points.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.plotting import PALETTE, tag_data_source
from fuzzymbc.processes import LiquidLevelTank

tank = LiquidLevelTank()
A, c, Ts = tank.area, tank.c, tank.dt
rng = np.random.default_rng(2)
u = np.repeat(rng.uniform(2.0, 9.8, 150), 12)
h = tank.simulate(u, x0=np.array([30.0]))[:, 0]

# [snippet:local]
model = FuzzyNARX(TSModel(n_sets=6, antecedent_features=[0]), na=1, nb=1).fit(
    u, h
)  # scheduling on h(k-1)
hs = np.linspace(8, 90, 60)
Fs = c * np.sqrt(hs)  # steady-state inputs
local = [
    model.local_arx_at(np.array([h0, F0]), method="lpv")
    for h0, F0 in zip(hs, Fs, strict=True)
]
pole_model = np.array([arx.poles[0].real for arx in local])
gain_model = np.array([arx.dcgain[0, 0] for arx in local])
pole_true = np.exp(-Ts / (2 * A * np.sqrt(hs) / c))
gain_true = 2 * np.sqrt(hs) / c
# [/snippet:local]

fig, axes = plt.subplots(2, 2, figsize=(9.5, 6))
Fg = np.linspace(Fs.min(), Fs.max(), 60)
axes[0, 0].plot(Fs, hs, color="black", lw=2.2, alpha=0.3, label="process")
axes[0, 0].plot(
    Fg,
    [float(np.ravel(model.steady_state([F]))[0]) for F in Fg],
    color=PALETTE[0],
    lw=1.3,
    label="fuzzy model",
)
axes[0, 0].set_xlabel(r"$F_s$")
axes[0, 0].set_ylabel(r"$h_s$ [cm]")
axes[0, 0].set_title("(a) steady-state characteristic", fontsize=9)
axes[0, 1].plot(
    hs,
    gain_true,
    color="black",
    lw=2.2,
    alpha=0.3,
    label="analytic linearization",
)
axes[0, 1].plot(
    hs, gain_model, color=PALETTE[0], lw=1.3, label="local fuzzy models"
)
axes[0, 1].set_title("(b) static gain K", fontsize=9)
axes[0, 1].set_xlabel(r"$h_s$ [cm]")
axes[1, 0].plot(
    hs, pole_true, color="black", lw=2.2, alpha=0.3, label="analytic"
)
axes[1, 0].plot(
    hs, pole_model, color=PALETTE[0], lw=1.3, label="local fuzzy models"
)
axes[1, 0].set_title("(c) pole of the local model", fontsize=9)
axes[1, 0].set_xlabel(r"$h_s$ [cm]")
for ax in (axes[0, 0], axes[0, 1], axes[1, 0]):
    ax.legend(fontsize=7)
ax = axes[1, 1]
for j, h0 in enumerate([10.0, 40.0, 80.0]):
    F0 = c * np.sqrt(h0)
    dF = 0.1 * F0
    resp = tank.simulate(np.full(60, F0 + dF), x0=np.array([h0]))[:, 0]
    ax.plot(
        np.arange(60) * Ts,
        (resp - h0) / (resp[-1] - h0),
        color=PALETTE[j],
        lw=1.3,
        label=f"$h_s$={h0:g} cm",
    )
ax.set_xlabel("time [s]")
ax.set_ylabel("normalized response")
ax.set_title("(d) step responses at three levels (process)", fontsize=9)
ax.legend(fontsize=7)
tag_data_source(axes[0, 0], measured=False)
fig.tight_layout()

RESULTS = {
    "op_gain_err": float(np.sqrt(np.mean((gain_model - gain_true) ** 2))),
    "op_pole_err": float(np.sqrt(np.mean((pole_model - pole_true) ** 2))),
    "op_pole_10": float(np.exp(-Ts / (2 * A * np.sqrt(10.0) / c))),
    "op_pole_80": float(np.exp(-Ts / (2 * A * np.sqrt(80.0) / c))),
}
print(RESULTS)
