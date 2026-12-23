> A TS model of the two-tank process (rules on the level, second-order local models) is identified with the prior-knowledge constraints of Example 4.6 (stable local models, positive gains) and used in a fuzzy MPC.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/13_adaptive_control/plot_01_adaptive_grey_box_mpc.html

# Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)

A TS model of the two-tank process (rules on the level, second-order local models) is identified with the prior-knowledge constraints of Example 4.6 (stable local models, positive gains) and used in a fuzzy MPC. During the experiment the outflow valve of the lower tank is partly closed (its coefficient drops by 30 %) — a time-varying plant. Three controllers are compared:

- the fixed model;

- recursive adaptation of the consequents (RLS with forgetting) — the model follows the plant but may lose its physical meaning;

- recursive adaptation followed by the projection onto the prior-knowledge constraints with the RLS covariance (the grey-box adaptive controller of the book).

Simulated process (the laboratory rig of the book is not available).

![plot 01 adaptive grey box mpc](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_adaptive_grey_box_mpc_001.png)

```
fixed model                  ISE before / after the change:    630.5 / 277591.5
adaptive                     ISE before / after the change:    626.2 /   2028.0
adaptive + prior knowledge   ISE before / after the change:    634.9 /   2044.8
share of samples with parameters violating the prior knowledge (adaptive, grey-box): [38.56427378964942, 0.0]

```

```Python
import numpy as np

from fuzzymbc import (
    FuzzyNARX,
    Partition,
    RuleAntecedent,
    TSModel,
    arx_constraints,
)
from fuzzymbc.control import [AdaptiveFuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.AdaptiveFuzzyMPC.html#fuzzymbc.control.AdaptiveFuzzyMPC), [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC), [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)
from fuzzymbc.plotting import [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)
from fuzzymbc.processes import [TwoTankSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html#fuzzymbc.processes.TwoTankSystem)

class ValveChange([TwoTankSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html#fuzzymbc.processes.TwoTankSystem)):
    """Two tanks whose lower outflow coefficient drops at a given time."""

    def __init__(self, t_change=3000.0, factor=0.7, **kw):
        self.t_change, self.factor, self.c2_0 = t_change, factor, 2.0
        super().__init__(**kw)

    def step(self, u, d=None):
        self.c2 = self.c2_0 * (
            self.factor if self.t >= self.t_change else 1.0
        )
        return super().step(u, d)

    def reset(self, x0=None):
        self.c2 = getattr(self, "c2_0", 2.0)
        return super().reset(x0)

plant = [TwoTankSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.TwoTankSystem.html#fuzzymbc.processes.TwoTankSystem)(dt=10.0)
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
u_id = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(4, 16, 150), 6)
y_id = plant.simulate(u_id)[:, 0]
cores = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(5, 60, 5)
ant = RuleAntecedent([Partition.ruspini(cores, name="h2(k-1)")])
# [snippet:adaptive]
prior = arx_constraints(
    5, na=2, nb=1, stable=True, gain=(0.0, 20.0), sign_pattern=True
)
ts = TSModel(
    antecedent=ant,
    antecedent_features=[0],
    estimation="global",
    constraints=prior,
)
model = FuzzyNARX(ts, na=2, nb=1).fit(u_id, y_id)
settings = dict(
    hp1=1, hp2=12, hc=2, lam=0.5, u_min=0.0, u_max=20.0, imc=False
)
rls = dict(forgetting=0.995, P0=10.0)
makers = {
    "fixed model": lambda m: [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(m, **settings),
    "adaptive": lambda m: [AdaptiveFuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.AdaptiveFuzzyMPC.html#fuzzymbc.control.AdaptiveFuzzyMPC)(m, **rls, **settings),
    "adaptive + prior knowledge": lambda m: [AdaptiveFuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.AdaptiveFuzzyMPC.html#fuzzymbc.control.AdaptiveFuzzyMPC)(
        m, **rls, constraints=prior, **settings
    ),
}
r = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([15.0, 25.0, 40.0, 30.0, 20.0, 35.0, 25.0, 45.0], 75)
x0 = plant.steady_state_state([7.0])
runs = 
for label, make in makers.items():
    # a fresh copy of the identified model for every controller
    m = FuzzyNARX(ts, na=2, nb=1).fit(u_id, y_id)
    plant_k = ValveChange(t_change=3000.0, dt=10.0)
    res = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
        plant_k, make(m), r, x0=x0, u0=[7.0], label=label
    )
    runs.append(res)
    res.info["controller"] = make
# [/snippet:adaptive]
half = len(r) * 2 // 5
for res in runs:
    print(
        f"{res.label:28s} ISE before / after the change: {[np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(res.error[:half] ** 2):8.1f} / "
        f"{[np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(res.error[half:] ** 2):8.1f}"
    )

def unstable_share(thetas):
    """Share of samples at which at least one adapted local model violates the prior knowledge."""
    bad = [prior.violation(th) > 1e-6 for th in thetas]
    return 100.0 * float([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(bad)) if bad else 0.0  # percent

shares = [unstable_share(res.info.get("theta", )) for res in runs[1:]]
print(
    "share of samples with parameters violating the prior knowledge (adaptive, grey-box):",
    shares,
)
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    runs,
    output_names=["$h_2$ [%]"],
    input_names=["F"],
    time_unit="s",
    u_limits=[0, 20],
)
for ax in axes:
    ax.axvline(3000.0, color="#999999", ls=":", lw=0.8)
axes[0].figure.tight_layout()
RESULTS = {
    "ex59_ise_after": [float([np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(res.error[half:] ** 2)) for res in runs],
    "ex59_violation": shares,
}

```

**Total running time of the script:** (0 minutes 9.146 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
