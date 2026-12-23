> Three MMF models pH(k+1)=f(F_NaOH(k),pH(k)) are built from the same identification data with 25 nodes: data only — unconstrained least squares;

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/05_mmf/plot_02_ph_mmf_prior.html

# MMF model of the pH process with prior knowledge (book Example 4.10)

Three MMF models $\mathrm{pH}(k+1)=f(F_{NaOH}(k),\mathrm{pH}(k))$ are built from the same identification data with 25 nodes:

1. **data only** — unconstrained least squares;

2. **monotonicity and stability** — the model increases in both inputs and the local models crossed by the steady-state (titration) curve satisfy $\partial f/\partial\mathrm{pH}(k)\le0.995$ (stable);

3. **+ steady-state gains** — in these simplices the static gain $K=g_F/(1-g_{pH})$ is kept within the range of the slopes of the titration curve (first-principles knowledge).

The constraints are linear in the node values, so every model is the solution of a QP ([`stability_gain_constraints()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.stability_gain_constraints.html#fuzzymbc.mmf.stability_gain_constraints)). The models are compared by free-run simulation; the steady-state curve and the stable simplices are drawn on the partition. The prior knowledge improves the steady-state behavior, which matters most for control (Example 5.1).

- ![data only, monotone + stable, + steady-state gains](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_ph_mmf_prior_001.png)- ![plot 02 ph mmf prior](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_02_ph_mmf_prior_002.png)```
free-run RMSE: {'data only': 0.3203976433718434, 'monotone + stable': 0.32645989903163364, '+ steady-state gains': 0.23210488394768344}
RMS steady-state error: {'data only': 0.204653260850338, 'monotone + stable': 0.17732151843482927, '+ steady-state gains': 0.1516307416025257}

``````Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, MMFModel
from fuzzymbc.datasets import [load_ph_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification), [load_ph_titration](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_titration.html#fuzzymbc.datasets.load_ph_titration)
from fuzzymbc.mmf import [stability_gain_constraints](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.stability_gain_constraints.html#fuzzymbc.mmf.stability_gain_constraints)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [plot_mmf_partition](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_mmf_partition.html#fuzzymbc.plotting.plot_mmf_partition), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)

data = [load_ph_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification)()
tit = [load_ph_titration](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_titration.html#fuzzymbc.datasets.load_ph_titration)()
X = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([data.f_naoh, data.ph])  # [F(k), pH(k)]
y = data.ph_next
Fs = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(tit.f_naoh.min(), tit.f_naoh.max(), 1001)
pHs = [np.interp](https://numpy.org/doc/stable/reference/generated/numpy.interp.html#numpy.interp)(Fs, tit.f_naoh, tit.ph)

# [snippet:prior]
# node positions from the data-only construction
base = MMFModel(n_nodes=25).fit(X, y)
models = {"data only": base}
cases = [("monotone + stable", False), ("+ steady-state gains", True)]
for name, gain in cases:

    def cons(mod, g=gain):
        return [stability_gain_constraints](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.stability_gain_constraints.html#fuzzymbc.mmf.stability_gain_constraints)(mod, Fs, pHs, gain_constraints=g)

    m = MMFModel(n_nodes=25, nodes=base.nodes_, constraints=cons)
    models[name] = m.fit(X, y)
# [/snippet:prior]

plant = [PHProcess](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3)
u_val = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(515, 525, 125), 10)
y_val = plant.simulate(u_val, x0=plant.steady_state_state([515.0]))[:, 0]
sims = {}
for name, m in models.items():
    # regressor order of the MMF model is [F, pH]: wrap it as y(k) = f(u(k-1), y(k-1))
    class _Swap:
        def __init__(self, mm):
            self.mm = mm

        def predict(self, P):
            return self.mm.predict([np.asarray](https://numpy.org/doc/stable/reference/generated/numpy.asarray.html#numpy.asarray)(P)[:, ::-1])

    narx = FuzzyNARX.from_model(
        _Swap(m),
        na=1,
        nb=1,
        y_range=([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([y.min()]), [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([y.max()])),
    )
    sims[name] = narx.simulate(u_val, y_val[:1], clip=True)
rmse = {k: float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((v - y_val) ** 2))) for k, v in sims.items()}
ss_err = {
    k: float(
        [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(
            [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
                [
                    (
                        FuzzyNARX.from_model(_Swap(m), 1, 1).steady_state(
                            f, 8.0
                        )
                        - pv
                    )
                    ** 2
                    for f, pv in zip(Fs[::50], pHs[::50])
                ]
            )
        )
    )
    for k, m in models.items()
}
print("free-run RMSE:", rmse)
print("RMS steady-state error:", ss_err)

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 3, figsize=(10, 3.2), sharey=True)
for ax, (name, m) in zip(axes, models.items()):
    lp = m.local_parameters()
    S = m.find_simplex([np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([Fs, pHs]))
    stable = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(len(m.simplices_), bool)
    stable[[np.unique](https://numpy.org/doc/stable/reference/generated/numpy.unique.html#numpy.unique)(S)] = lp[[np.unique](https://numpy.org/doc/stable/reference/generated/numpy.unique.html#numpy.unique)(S), 1] < 1
    [plot_mmf_partition](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_mmf_partition.html#fuzzymbc.plotting.plot_mmf_partition)(
        m,
        ax=ax,
        steady_state=(Fs, pHs),
        highlight=stable,
        xlabel="$F_{NaOH}(k)$",
    )
    ax.set_title(name, fontsize=9)
axes[0].set_ylabel("pH(k)")
fig.tight_layout()

t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(u_val)) * 0.2
fig2, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(8, 2.8))
ax.plot(t, y_val, color="black", lw=1.0, label="process")
for j, (name, ys) in enumerate(sims.items()):
    ax.plot(
        t,
        ys,
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
        lw=0.9,
        ls=["--", "-.", "-"][j],
        label=f"{name} ({rmse[name]:.3f})",
    )
ax.set_xlabel("time [min]")
ax.set_ylabel("pH")
ax.legend(fontsize=7, frameon=False, loc="lower right")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(ax, measured=False)
fig2.tight_layout()
RESULTS = {
    "ex410_rmse": list(rmse.values()),
    "ex410_ss_err": list(ss_err.values()),
}

```**Total running time of the script:** (1 minutes 14.612 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
