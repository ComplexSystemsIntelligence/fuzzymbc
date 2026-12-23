r"""
Evolving TS model on a drifting process (Angelov & Filev 2004)
==============================================================

The 2003 book adapts the consequents of a fixed rule base (Section 5.9).
Evolving TS (eTS) models also grow their rule base from the data stream: a
sample whose potential (data density) exceeds that of every focal point
becomes the focal point of a new rule (eTS+ also creates a rule for a sample of
low potential far from all rules, which follows a drift early). The two-tank process is operated in
a low region first and moved to a high region later; a batch TS model
identified on the first half extrapolates badly, while eTS adds rules when
the new region appears. Its consequents are estimated by locally weighted
RLS, so the rules remain local models (``interpretation_ == "local"``).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import EvolvingTS, TSModel, make_regressors
from fuzzymbc.plotting import PALETTE, tag_data_source
from fuzzymbc.processes import TwoTankSystem

plant = TwoTankSystem(dt=10.0)
rng = np.random.default_rng(2)
T = 1600
level = np.r_[np.full(T // 2, 6.0), np.full(T // 2, 14.0)]
u = level + rng.uniform(-3, 3, T)
y = plant.simulate(u, x0=plant.steady_state_state([6.0]))[:, 0]
Phi, target, lag = make_regressors(y, u, na=2, nb=1, nk=1)
target = target[:, 0]

# [snippet:ets]
# normalization ranges (known instrument ranges)
lo = np.r_[Phi.min(0), target.min()]
hi = np.r_[Phi.max(0), target.max()]
ets = EvolvingTS(radius=0.8, input_range=(lo, hi))
pred = np.zeros(len(target))
for k, (phi, t) in enumerate(zip(Phi, target)):
    # predict first, then learn from the new sample
    pred[k] = ets.predict(phi[None])[0] if k > 0 else t
    ets.partial_fit(phi, t)
print("rules after the stream:", ets.n_rules_)
# [/snippet:ets]
half = len(target) // 2
batch = TSModel(antecedent="mgg", n_rules=3, random_state=0).fit(
    Phi[:half], target[:half]
)
pred_batch = batch.predict(Phi)
e_ets = np.abs(pred - target)
e_batch = np.abs(pred_batch - target)
rm = {
    "eTS (second half)": float(np.sqrt(np.mean(e_ets[half:] ** 2))),
    "batch model (second half)": float(np.sqrt(np.mean(e_batch[half:] ** 2))),
}
print(rm)

tt = (np.arange(len(target)) + lag) * plant.dt / 60
fig, axes = plt.subplots(3, 1, figsize=(8, 5.6), sharex=True)
axes[0].plot(tt, target, color="black", lw=0.8, label="process $h_2$")
axes[0].plot(
    tt, pred, color=PALETTE[0], lw=0.8, ls="--", label="eTS, one step ahead"
)
axes[0].set_ylabel("level [%]")
axes[0].legend(fontsize=7, frameon=False)
tag_data_source(axes[0], measured=False, loc="lower right")
axes[1].semilogy(
    tt,
    e_batch + 1e-6,
    color=PALETTE[1],
    lw=0.6,
    label="batch TS (first half only)",
)
axes[1].semilogy(tt, e_ets + 1e-6, color=PALETTE[0], lw=0.6, label="eTS")
axes[1].set_ylabel("|error|")
axes[1].legend(fontsize=7, frameon=False)
axes[2].step(tt, ets.n_rules_history_, where="post", color=PALETTE[2])
axes[2].set_ylabel("rules")
axes[2].set_xlabel("time [min]")
fig.tight_layout()
RESULTS = {
    "ets_rules": int(ets.n_rules_),
    "ets_rmse": rm["eTS (second half)"],
    "batch_rmse": rm["batch model (second half)"],
}
