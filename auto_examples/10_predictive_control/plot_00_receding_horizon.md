> At every sample k a predictive controller looks H_p steps into the future. It splits the predicted output into the free response (what would happen if the input stayed at u(k-1)) and the forced response (the effect of the future…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_00_receding_horizon.html

# The receding-horizon principle and the tuning parameters of MPC

At every sample $k$ a predictive controller looks $H_p$ steps into the future. It splits the predicted output into the *free response* (what would happen if the input stayed at $u(k-1)$) and the *forced response* (the effect of the future moves $\Delta u(k),\dots,\Delta u(k+H_c-1)$), chooses the moves that bring the prediction closest to the reference without moving the input too much, applies only the first move, and repeats the whole computation at $k+1$ with the new measurement.

Figure 1 freezes the controller of the Hammerstein system of the book at one sample after a set-point change: the past, the reference over the horizon, the free response, the optimal predicted output and the planned input sequence. Figure 2 shows how the three tuning parameters change the closed loop: a longer prediction horizon $H_p$ and a larger move suppression $\lambda$ make the response calmer, a longer control horizon $H_c$ gives the controller more freedom (and more computation).

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.control import [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC), [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)

plant = [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
u_id = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(1, 2, 60), 10)
model = FuzzyNARX(TSModel(n_sets=[3, 5]), na=1, nb=1).fit(
    u_id, plant.simulate(u_id)[:, 0]
)
r = [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[[np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(20, 5.0), [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)(40, 6.5)]

# [snippet:mpc]
horizons = dict(hp1=1, hp2=12, hc=3, lam=0.5)
limits = dict(u_min=1.0, u_max=2.0, du_max=0.25)
mpc = [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(
    model,
    **horizons,
    **limits,
    linearization="taylor",
    free_response="nonlinear",
    record=True,
)
res = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)([HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)(), mpc, r, u0=[1.5])
# what the controller planned at k = 22
snap = mpc.info["predictions"][22]
# [/snippet:mpc]

k0 = 22
H = mpc.hp2
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    2, 1, figsize=(8, 5), sharex=True, height_ratios=[2, 1.2]
)
ax = axes[0]
past = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(0, k0 + 1)
fut = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(k0 + 1, k0 + H + 1)
ax.axvspan(k0 + 0.5, k0 + H + 0.5, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[5], alpha=0.08)
ax.step(
    [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(r)),
    r,
    where="post",
    color="#888888",
    lw=1.0,
    label="reference",
)
ax.plot(
    past,
    res.y[: k0 + 1, 0],
    "o-",
    color="black",
    ms=3,
    lw=1.0,
    label="measured output (past)",
)
ax.plot(
    fut,
    snap["free"][:, 0],
    "s--",
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1],
    ms=3,
    lw=1.0,
    label="free response (input held)",
)
ax.plot(
    fut,
    snap["predicted"][:, 0],
    "o-",
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0],
    ms=3,
    lw=1.3,
    label="optimal prediction",
)
ax.axvline(k0 + 0.5, color="black", lw=0.8)
ax.text(k0 + 0.7, 4.75, "now: k", fontsize=8)
ax.text(k0 + H - 3, 4.75, rf"$H_p$ = {H}", fontsize=8)
ax.set_ylabel("y")
ax.set_ylim(4.6, max(7.2, float(snap["free"][:, 0].max()) + 0.2))
ax.legend(fontsize=7, loc="upper left")
ax = axes[1]
ax.step(
    past,
    res.u[: k0 + 1, 0],
    where="post",
    color="black",
    lw=1.2,
    label="past input",
)
U = snap["inputs"][:, 0]
ax.step(
    [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[k0, fut[:-1]],
    U,
    where="post",
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0],
    lw=1.4,
    label="planned input",
)
for j in range(mpc.hc):
    ax.plot(k0 + j, U[j], "o", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0], ms=4)
ax.axvspan(k0 - 0.5, k0 + mpc.hc - 0.5, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[2], alpha=0.12)
ax.text(k0 - 0.3, 1.03, rf"$H_c$ = {mpc.hc} moves", fontsize=8)
ax.axhline(2.0, color="#888888", ls="--", lw=0.8)
ax.axhline(1.0, color="#888888", ls="--", lw=0.8)
ax.set_ylabel("u")
ax.set_xlabel("k")
ax.set_xlim(10, k0 + H + 1)
ax.legend(fontsize=7, loc="lower right")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[0], measured=False, loc="lower right")
fig.tight_layout()

```

![plot 00 receding horizon](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_00_receding_horizon_001.png)

Tuning: prediction horizon, control horizon and move suppression.

```Python
r2 = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([5.0, 6.5, 5.5], 40)
settings = {
    "(a) prediction horizon $H_p$": [("hp2", 3), ("hp2", 8), ("hp2", 20)],
    "(b) control horizon $H_c$": [("hc", 1), ("hc", 2), ("hc", 5)],
    r"(c) move suppression $\lambda$": [
        ("lam", 0.05),
        ("lam", 0.5),
        ("lam", 5.0),
    ],
}
base = dict(
    hp1=1, hp2=10, hc=2, lam=0.5, u_min=1.0, u_max=2.0, linearization="taylor"
)
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    2, 3, figsize=(11, 4.6), sharex=True, height_ratios=[2, 1]
)
ise = {}
for col, (title, variants) in enumerate(settings.items()):
    for j, (name, val) in enumerate(variants):
        kw = dict(base, **{name: val})
        out = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
            [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)(), [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(model, **kw), r2, u0=[1.5]
        )
        ise[f"tune_{name}_{str(val).replace('.', 'p')}"] = float(out.ise[0])
        ise[f"tv_{name}_{str(val).replace('.', 'p')}"] = float(
            out.total_variation[0]
        )
        axes[0, col].plot(
            out.y[:, 0],
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
            lw=1.2,
            label=f"{name.replace('hp2', 'Hp')}={val:g}",
        )
        axes[1, col].step(
            [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(out.u)),
            out.u[:, 0],
            where="post",
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
            lw=1.0,
        )
    axes[0, col].step(
        [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(r2)), r2, where="post", color="#888888", lw=0.8
    )
    axes[0, col].set_title(title, fontsize=9)
    axes[0, col].legend(fontsize=7)
    axes[1, col].set_xlabel("k")
axes[0, 0].set_ylabel("y")
axes[1, 0].set_ylabel("u")
fig.tight_layout()

RESULTS = ise
print(RESULTS)

```

![(a) prediction horizon $H_p$, (b) control horizon $H_c$, (c) move suppression $\lambda$](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_00_receding_horizon_002.png)

```
{'tune_hp2_3': 1.834751410239832, 'tv_hp2_3': 2.431028242850592, 'tune_hp2_8': 1.8756759622855657, 'tv_hp2_8': 2.4730706434195895, 'tune_hp2_20': 3.5395413343470126, 'tv_hp2_20': 5.607764255086044, 'tune_hc_1': 5.57138593196444, 'tv_hc_1': 1.0000691489117004, 'tune_hc_2': 1.9813619345752782, 'tv_hc_2': 2.536234273566022, 'tune_hc_5': 1.8532716192800665, 'tv_hc_5': 2.967098433233364, 'tune_lam_0p05': 2.8770773953639224, 'tv_lam_0p05': 9.813299045120294, 'tune_lam_0p5': 1.9813619345752782, 'tv_lam_0p5': 2.536234273566022, 'tune_lam_5p0': 3.1323538044745667, 'tv_lam_5p0': 1.3033051492190082}

```

**Total running time of the script:** (0 minutes 6.245 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
