r"""
Inverse MMF-model based IMC of the pH process (book Example 5.1)
================================================================

The three MMF models of Example 4.10 (data only; monotone and stable;
additionally with steady-state gain constraints) are inverted in an
internal model control (IMC) scheme: the control signal solves
:math:`f(\mathrm{pH}(k),F(k))=w_f(k)-e_f(k)`, with the filtered reference
:math:`w_f` and the filtered difference :math:`e_f` between the process and
the internal model. Because every simplex is an affine local model, the
inverse is exact and cheap. A fourth controller uses a linear ARX model (an
IMC with a linear model is equivalent to a PID controller). Performance is
measured by the integral squared error (ISE, book eq. 5.6) over 250 min of
set-point changes. Simulated process.
"""

# %%
import numpy as np

from fuzzymbc import FuzzyNARX, MMFModel, Partition, RuleAntecedent, TSModel
from fuzzymbc.control import InverseModelController, simulate_closed_loop
from fuzzymbc.datasets import load_ph_identification, load_ph_titration
from fuzzymbc.mmf import stability_gain_constraints
from fuzzymbc.plotting import plot_closed_loop
from fuzzymbc.processes import PHProcess

data = load_ph_identification()
tit = load_ph_titration()
u, y = (
    data.f_naoh,
    data.ph,
)  # consecutive samples: y(k+1) = ph_next[k] = ph[k+1]
Fs = np.linspace(tit.f_naoh.min(), tit.f_naoh.max(), 1001)
pHs = np.interp(Fs, tit.f_naoh, tit.ph)
yr = (np.array([y.min()]), np.array([y.max()]))

# [snippet:imc]
# NARX regressor [pH(k-1), F(k-1)]: y is index 0, u is index 1
base = FuzzyNARX(MMFModel(n_nodes=25), na=1, nb=1).fit(u, y)
models = {"Model 1: data only": base}
cases = [
    ("Model 2: monotone + stable", False),
    ("Model 3: + gain constraints", True),
]
for name, gain in cases:

    def cons(mod, g=gain):
        return stability_gain_constraints(
            mod, Fs, pHs, u_index=1, y_index=0, gain_constraints=g
        )

    mmf = MMFModel(n_nodes=25, nodes=base.model_.nodes_, constraints=cons)
    models[name] = FuzzyNARX(mmf, na=1, nb=1).fit(u, y)
# a linear model: one rule that is always active
always = Partition.trapezoids([(-np.inf, -np.inf, np.inf, np.inf)])
linear = TSModel(antecedent=RuleAntecedent([always]), estimation="global")
models["linear model (IMC = PID)"] = FuzzyNARX(linear, na=1, nb=1).fit(u, y)

r = np.repeat([7.0, 9.0, 8.0, 10.0, 7.5, 8.5], 210)[:1250]
results = []
for name, m in models.items():
    ctrl = InverseModelController(
        m, reference_filter=0.6, error_filter=0.6, u_min=512.0, u_max=525.0
    )
    plant = PHProcess(u_min=512.0, u_max=525.0)
    x0 = plant.steady_state_state([515.0])
    res = simulate_closed_loop(plant, ctrl, r, x0=x0, label=name)
    results.append(res)
    print(f"{name:32s} ISE = {res.ise[0] * plant.dt:7.2f}")
# [/snippet:imc]

axes = plot_closed_loop(
    [results[2], results[3]],
    output_names=["pH"],
    input_names=["$F_{NaOH}$"],
    time_unit="min",
    u_limits=[512, 525],
)
axes[0].figure.tight_layout()
RESULTS = {
    f"ex51_ise_{i}": float(res.ise[0] * 0.2) for i, res in enumerate(results)
}
