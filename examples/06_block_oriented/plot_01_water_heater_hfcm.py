r"""
HFCM of an electrical water heater (book Example 4.11)
======================================================

The outlet temperature of the water heater of Appendix A.2 depends on the
heating signal :math:`u` through a static nonlinearity (the power of the
cartridge, :math:`Q(u)=Q_M[u-\sin(2\pi u)/(2\pi)]`) and on the flow rate
:math:`F`, which changes both the gain and the dynamics. Following the book:

1. step experiments at several :math:`u_s` (constant :math:`F`) show that
   the *normalized* impulse responses coincide — the dynamics do not depend
   on :math:`u`; at several :math:`F` the normalized IRMs differ;
2. the IRM is a two-time-constant residence-time density
   :math:`h(t)\propto p^2te^{-pt}`, fitted per flow rate, with
   :math:`p(F)=p_a(F/F_0)^{p_b}` (:class:`~fuzzymbc.GammaIRM`);
3. the static part is the 7 × 5 table of steady states of the book,
   interpolated by a zero-order grid TS model on :math:`(u_s,F)`.

The HFCM needs no dynamic identification data beyond the step tests and is
validated in free run with changing heating signal *and* flow rate.
Simulated data (the simulator reproduces the book's steady states exactly).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

from fuzzymbc import HFCM, GammaIRM, Partition, RuleAntecedent, TSModel
from fuzzymbc.datasets import load_water_heater_steady_states
from fuzzymbc.dynamic import fit_gamma_irm
from fuzzymbc.plotting import PALETTE, tag_data_source
from fuzzymbc.processes import WaterHeater

wh = WaterHeater()
dt, N = wh.dt, 100


def normalized_irm(us, F, du=0.05):
    d = [F, 11.8, 21.6]
    x0 = wh.steady_state_state([us], d)
    y = wh.simulate(np.full(N + 1, us + du), d=np.tile(d, (N + 1, 1)), x0=x0)[
        :, 0
    ]
    srm = (y - y[0]) / du
    irm = np.diff(srm)
    return srm[1:], irm / irm.sum()


# [snippet:irm]
# dynamic part: a gamma-type IRM fitted at five flow rates ...
flows = [50.0, 60.0, 70.0, 80.0, 90.0]
p_fit = [fit_gamma_irm(normalized_irm(0.45, F)[1], dt) for F in flows]
# ... and its parameter scheduled by the flow: p = pa (F/70)^pb
law = lambda F, a, b: a * (F / 70.0) ** b
(pa, pb), _ = curve_fit(law, flows, p_fit, p0=[0.06, 0.5])
irm = GammaIRM(p=lambda d: pa * (d[0] / 70.0) ** pb)  # d = [F]
# static part: the table of steady states on a Ruspini grid
st = load_water_heater_steady_states()
parts = [
    Partition.ruspini(st.u, name="u_s"),
    Partition.ruspini(st.F, name="F"),
]
UU, FF = np.meshgrid(st.u, st.F)
grid = np.column_stack([UU.ravel(), FF.ravel()])
static = TSModel(antecedent=RuleAntecedent(parts), order=0)
static.fit(grid, st.T_out.ravel())
hfcm = HFCM(static, irm, n_irm=N, dt=dt)
print(f"p(F) = {pa:.4f} (F/70)^{pb:.3f}")
# [/snippet:irm]

fig, axes = plt.subplots(2, 2, figsize=(9, 4.8), sharex=True)
t = np.arange(1, N + 1) * dt
for j, us in enumerate([0.05, 0.25, 0.45, 0.65, 0.85]):
    srm, h = normalized_irm(us, 70.0)
    axes[0, 0].plot(t, srm, color=PALETTE[j], lw=1, label=f"$u_s$={us}")
    axes[1, 0].plot(t, h, color=PALETTE[j], lw=1)
for j, F in enumerate(flows):
    srm, h = normalized_irm(0.45, F)
    axes[0, 1].plot(t, srm, color=PALETTE[j], lw=1, label=f"F={F:.0f} l/h")
    axes[1, 1].plot(t, h, color=PALETTE[j], lw=1)
    axes[1, 1].plot(
        t, irm.weights(N, dt, [F]), color=PALETTE[j], lw=0.8, ls=":"
    )
axes[0, 0].set_ylabel("step response [°C]")
axes[1, 0].set_ylabel("normalized IRM")
axes[0, 0].set_title("(a) F = 70 l/h, different $u_s$", fontsize=9)
axes[0, 1].set_title(
    "(b) $u_s$ = 0.45, different F (dotted: fitted)", fontsize=9
)
for ax in axes[0]:
    ax.legend(fontsize=7, frameon=False)
for ax in axes[1]:
    ax.set_xlabel("time [s]")
fig.tight_layout()

rng = np.random.default_rng(0)
T = 900
u = np.repeat(rng.uniform(0.1, 0.9, T // 30), 30)
F = np.repeat(rng.uniform(55, 85, T // 150), 150)
D = np.column_stack([F, np.full(T, 11.8), np.full(T, 21.6)])
y = wh.simulate(u, d=D, x0=wh.steady_state_state([u[0]], D[0]))[:, 0]
y_hfcm = hfcm.simulate(u, d=F[:, None], u0=u[0])
rmse = float(np.sqrt(np.mean((y - y_hfcm) ** 2)))
print(f"HFCM free-run RMSE: {rmse:.3f} °C")
tt = np.arange(T) * dt
fig2, axes2 = plt.subplots(3, 1, figsize=(8, 5.2), sharex=True)
axes2[0].plot(tt, y, color="black", lw=1, label="process")
axes2[0].plot(
    tt,
    y_hfcm,
    color=PALETTE[0],
    ls="--",
    lw=1,
    label=f"HFCM (free run), RMSE {rmse:.2f} °C",
)
axes2[0].set_ylabel("$T_{out}$ [°C]")
axes2[0].legend(fontsize=8, frameon=False)
tag_data_source(axes2[0], measured=False, loc="lower right")
axes2[1].step(tt, u, where="post", color=PALETTE[1], lw=0.9)
axes2[1].set_ylabel("u")
axes2[2].step(tt, F, where="post", color=PALETTE[2], lw=0.9)
axes2[2].set_ylabel("F [l/h]")
axes2[2].set_xlabel("time [s]")
fig2.tight_layout()
RESULTS = {"ex411_pa": pa, "ex411_pb": pb, "ex411_rmse": rmse}
