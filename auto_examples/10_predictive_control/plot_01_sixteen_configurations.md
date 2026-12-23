> A TS-model-based predictive controller is defined by four choices: identification of the consequents: local or global;

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_01_sixteen_configurations.html

# Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3)

A TS-model-based predictive controller is defined by four choices:

- **identification** of the consequents: local or global;

- **linearization** for the forced response: LPV interpretation of the rule consequents or Taylor expansion of the model;

- **free response**: from the nonlinear fuzzy model or from the extracted linear model;

- **IMC**: filtered model error modifies the set point or not.

All 16 combinations control the Hammerstein system of Example 3.2 with $H_{p1}=1$, $H_{p2}=5$, $H_c=1$, $\lambda=0$; the performance index is the MSE of the control error. A nonlinear MPC that optimizes the fuzzy model’s multi-step prediction directly (Gauss–Newton SQP, `strategy="nmpc"`) is added for reference. The book’s conclusion is reproduced: a globally identified model must not be interpreted locally (LPV), while a Taylor linearization of the same model works; locally identified models work with both.

![plot 01 sixteen configurations](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_sixteen_configurations_001.png)

```
identification linearization free_response   IMC      MSE
         local           lpv     nonlinear False 0.066264
         local           lpv     nonlinear  True 0.065801
         local           lpv        linear False 0.066264
         local           lpv        linear  True 0.065801
         local        taylor     nonlinear False 0.066607
         local        taylor     nonlinear  True 0.066106
         local        taylor        linear False 0.066607
         local        taylor        linear  True 0.066106
        global           lpv     nonlinear False 0.086228
        global           lpv     nonlinear  True 0.086228
        global           lpv        linear False 0.086228
        global           lpv        linear  True 0.086228
        global        taylor     nonlinear False 0.066642
        global        taylor     nonlinear  True 0.066642
        global        taylor        linear False 0.066642
        global        taylor        linear  True 0.066642
nonlinear MPC (global model): MSE = 0.0646

```

```Python
import itertools

import numpy as np
import pandas as pd

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.control import [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC), [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)
from fuzzymbc.plotting import [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)
from fuzzymbc.processes import [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)

rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
u = rng.uniform(1.0, 2.0, 1000)
y = [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)().simulate(u)[:, 0]
ant = RuleAntecedent([Partition.ruspini([1.0, 2.0], name="u(k-1)")])
models = {
    est: FuzzyNARX(
        TSModel(antecedent=ant, antecedent_features=[1], estimation=est),
        na=1,
        nb=1,
    ).fit(u, y)
    for est in ("local", "global")
}
r = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)([4.5, 5.5, 7.0, 4.2, 6.0, 7.5, 5.0, 4.5, 6.5, 5.0], 50)

# [snippet:configs]
settings = dict(hp1=1, hp2=5, hc=1, lam=0.0, u_min=1.0, u_max=2.0)
choices = [itertools.product](https://docs.python.org/3/library/itertools.html#itertools.product)(
    ("local", "global"),
    ("lpv", "taylor"),
    ("nonlinear", "linear"),
    (False, True),
)
rows, runs = , {}
for est, lin, free, imc in choices:
    ctrl = [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(
        models[est],
        linearization=lin,
        free_response=free,
        imc=imc,
        **settings,
    )
    label = f"{est}/{lin}/{free}/{'IMC' if imc else '-'}"
    res = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)([HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)(), ctrl, r, label=label)
    rows.append(
        dict(
            identification=est,
            linearization=lin,
            free_response=free,
            IMC=imc,
            MSE=float(res.mse[0]),
        )
    )
    runs[label] = res
nmpc = [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(models["global"], strategy="nmpc", **settings)
res_nmpc = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
    [HammersteinSystem](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html#fuzzymbc.processes.HammersteinSystem)(), nmpc, r, label="global model, nonlinear MPC"
)
table = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(rows)
print(table.to_string(index=False))
print(f"nonlinear MPC (global model): MSE = {res_nmpc.mse[0]:.4f}")
# [/snippet:configs]

shown = [runs["global/taylor/nonlinear/-"], runs["global/lpv/nonlinear/-"]]
shown[0].label, shown[1].label = (
    "global model, Taylor linearization",
    "global model, LPV interpretation",
)
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    shown, output_names=["y"], input_names=["u"], u_limits=[1, 2]
)
axes[0].figure.tight_layout()
RESULTS = {
    "ex53_table": table.round(4).to_dict("records"),
    "ex53_nmpc": float(res_nmpc.mse[0]),
}

```

**Total running time of the script:** (0 minutes 18.468 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
