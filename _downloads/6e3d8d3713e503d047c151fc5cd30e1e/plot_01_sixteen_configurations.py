r"""
Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3)
=============================================================================================

A TS-model-based predictive controller is defined by four choices:

* **identification** of the consequents: local or global;
* **linearization** for the forced response: LPV interpretation of the rule
  consequents or Taylor expansion of the model;
* **free response**: from the nonlinear fuzzy model or from the extracted
  linear model;
* **IMC**: filtered model error modifies the set point or not.

All 16 combinations control the Hammerstein system of Example 3.2 with
:math:`H_{p1}=1`, :math:`H_{p2}=5`, :math:`H_c=1`, :math:`\lambda=0`; the
performance index is the MSE of the control error. A nonlinear MPC that
optimizes the fuzzy model's multi-step prediction directly (Gauss–Newton
SQP, ``strategy="nmpc"``) is added for reference. The book's conclusion is
reproduced: a globally identified model must not be interpreted locally (LPV),
while a Taylor linearization of the same model works; locally identified
models work with both.
"""

# %%
import itertools

import numpy as np
import pandas as pd

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.control import FuzzyMPC, simulate_closed_loop
from fuzzymbc.plotting import plot_closed_loop
from fuzzymbc.processes import HammersteinSystem

rng = np.random.default_rng(0)
u = rng.uniform(1.0, 2.0, 1000)
y = HammersteinSystem().simulate(u)[:, 0]
ant = RuleAntecedent([Partition.ruspini([1.0, 2.0], name="u(k-1)")])
models = {
    est: FuzzyNARX(
        TSModel(antecedent=ant, antecedent_features=[1], estimation=est),
        na=1,
        nb=1,
    ).fit(u, y)
    for est in ("local", "global")
}
r = np.repeat([4.5, 5.5, 7.0, 4.2, 6.0, 7.5, 5.0, 4.5, 6.5, 5.0], 50)

# [snippet:configs]
settings = dict(hp1=1, hp2=5, hc=1, lam=0.0, u_min=1.0, u_max=2.0)
choices = itertools.product(
    ("local", "global"),
    ("lpv", "taylor"),
    ("nonlinear", "linear"),
    (False, True),
)
rows, runs = [], {}
for est, lin, free, imc in choices:
    ctrl = FuzzyMPC(
        models[est],
        linearization=lin,
        free_response=free,
        imc=imc,
        **settings,
    )
    label = f"{est}/{lin}/{free}/{'IMC' if imc else '-'}"
    res = simulate_closed_loop(HammersteinSystem(), ctrl, r, label=label)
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
nmpc = FuzzyMPC(models["global"], strategy="nmpc", **settings)
res_nmpc = simulate_closed_loop(
    HammersteinSystem(), nmpc, r, label="global model, nonlinear MPC"
)
table = pd.DataFrame(rows)
print(table.to_string(index=False))
print(f"nonlinear MPC (global model): MSE = {res_nmpc.mse[0]:.4f}")
# [/snippet:configs]

shown = [runs["global/taylor/nonlinear/-"], runs["global/lpv/nonlinear/-"]]
shown[0].label, shown[1].label = (
    "global model, Taylor linearization",
    "global model, LPV interpretation",
)
axes = plot_closed_loop(
    shown, output_names=["y"], input_names=["u"], u_limits=[1, 2]
)
axes[0].figure.tight_layout()
RESULTS = {
    "ex53_table": table.round(4).to_dict("records"),
    "ex53_nmpc": float(res_nmpc.mse[0]),
}
