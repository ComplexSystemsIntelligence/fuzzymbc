> The rule-based fuzzy PI controller of Chapter 2 (nine rules on the error and its change, five output terms, Mamdani inference) is used in velocity form, u(k)=u(k-1)+K_Δ uf(K_e e(k), K_Δ eΔ e(k)), to control the level of the tank…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_00_fuzzy_pi_control.html

# A fuzzy PI controller in the loop

The rule-based fuzzy PI controller of Chapter 2 (nine rules on the error and its change, five output terms, Mamdani inference) is used in velocity form, $u(k)=u(k-1)+K_{\Delta u}f(K_e e(k), K_{\Delta e}\Delta e(k))$, to control the level of the tank of Appendix A. The scaling factors are chosen so that near the set point it has the same gains as the linear PI controller of the inverse-control example ($K=0.6$, $T_i=60$ s). Away from the set point the rule table makes the controller nonlinear: for errors beyond the span of the scaled error the integral action saturates. Neither controller uses a model of the process.

- ![plot 00 fuzzy pi control](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_00_fuzzy_pi_control_001.png)- ![plot 00 fuzzy pi control](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_00_fuzzy_pi_control_002.png)```
linear PI  ISE =    9886.4
fuzzy PI   ISE =   10639.2
scaling factors: Ke = 0.02, Kde = 0.120, Kdu = 10.000

``````Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.control import (
    [FuzzyPIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyPIController.html#fuzzymbc.control.FuzzyPIController),
    [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController),
    [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop),
)
from fuzzymbc.fuzzy import (
    FuzzySystem,
    Inference,
    LinguisticVariable,
    RuleBase,
    Term,
    Triangular,
)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [LiquidLevelTank](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html#fuzzymbc.processes.LiquidLevelTank)

# [snippet:rules]
labels = ["negative", "zero", "positive"]
e = LinguisticVariable.ruspini("e", [-1, 0, 1], labels=labels)
de = LinguisticVariable.ruspini("Δe", [-1, 0, 1], labels=labels)
peaks = {"NB": -1, "NS": -0.5, "ZE": 0, "PS": 0.5, "PB": 1}
du = LinguisticVariable(
    "Δu", [Triangular(p - 0.5, p, p + 0.5, label=t) for t, p in peaks.items()]
)
# diagonal rule table: Δu grows with e + Δe
out = {-2: "NB", -1: "NS", 0: "ZE", 1: "PS", 2: "PB"}
lev = {"negative": -1, "zero": 0, "positive": 1}
table = lambda t: Term(out[lev[t["e"]] + lev[t["Δe"]]])
rules = RuleBase.grid({"e": labels, "Δe": labels}, table)
fis = FuzzySystem([e, de], rules, output=du, inference=Inference())
# [/snippet:rules]

# [snippet:loop]
tank = [LiquidLevelTank](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html#fuzzymbc.processes.LiquidLevelTank)()
K, Ti = 0.6, 60.0
# near zero f(x1, x2) ~ (x1 + x2) / 2, so match K and K Ts / Ti
Ke = 0.02  # errors beyond 50 cm count as 'positive'
Kdu = 2 * K * tank.dt / Ti / Ke
Kde = 2 * K / Kdu
controllers = {
    "linear PI": [PIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PIController.html#fuzzymbc.control.PIController)(K=K, Ti=Ti, dt=tank.dt, u_min=0, u_max=15),
    "fuzzy PI": [FuzzyPIController](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyPIController.html#fuzzymbc.control.FuzzyPIController)(fis, Ke, Kde, Kdu, u_min=0, u_max=15),
}
r = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([10.0, 15.0, 10.0, 60.0, 90.0, 95.0], 60)
results = {}
for name, ctrl in controllers.items():
    res = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)([LiquidLevelTank](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.LiquidLevelTank.html#fuzzymbc.processes.LiquidLevelTank)(), ctrl, r, x0=[10.0])
    results[name] = res
    print(f"{name:10s} ISE = {res.ise[0]:9.1f}")
print(f"scaling factors: Ke = {Ke}, Kde = {Kde:.3f}, Kdu = {Kdu:.3f}")
# [/snippet:loop]

t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(r)) * tank.dt / 60
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(8, 4.6), sharex=True)
axes[0].plot(t, r, color="black", lw=0.8, ls=":", label="set point")
for j, (name, res) in enumerate(results.items()):
    axes[0].plot(t, res.y[:, 0], color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], lw=1.2, label=name)
    axes[1].plot(t, res.u[:, 0], color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], lw=1.0)
axes[0].set_ylabel("level h [cm]")
axes[0].legend(fontsize=7, frameon=False)
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[0], measured=False)
axes[1].set_ylabel("inflow F")
axes[1].set_xlabel("time [min]")
fig.tight_layout()

g = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-1, 1, 41)
E, D = [np.meshgrid](https://numpy.org/doc/stable/reference/generated/numpy.meshgrid.html#numpy.meshgrid)(g, g)
Z = fis.predict([np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([E.ravel(), D.ravel()])).reshape(E.shape)
fig2, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(4.2, 3.4))
cs = ax.contourf(E, D, Z, levels=15, cmap="RdBu_r")
fig2.colorbar(cs, ax=ax, label="Δu (scaled)")
ax.set_xlabel("scaled error $K_e e$")
ax.set_ylabel("scaled change $K_{Δe}Δe$")
fig2.tight_layout()

RESULTS = {
    "fpi_ise_lin": float(results["linear PI"].ise[0]),
    "fpi_ise_fuz": float(results["fuzzy PI"].ise[0]),
    "fpi_kde": float(Kde),
    "fpi_kdu": float(Kdu),
}

```**Total running time of the script:** (0 minutes 1.175 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
