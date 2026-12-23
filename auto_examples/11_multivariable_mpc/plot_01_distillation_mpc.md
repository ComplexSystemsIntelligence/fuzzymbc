> The MIMO TS model of Example 4.3 (16 rules on the two impurities, second-order local 2 × 2 ARX models, locally estimated) is used in the multivariable GPC with H_p1=2, H_p2=8, H_c=2 (book values);

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/11_multivariable_mpc/plot_01_distillation_mpc.html

# Multivariable fuzzy MPC of a distillation column (book Example 5.5)

The MIMO TS model of Example 4.3 (16 rules on the two impurities, second-order local 2 × 2 ARX models, locally estimated) is used in the multivariable GPC with $H_{p1}=2$, $H_{p2}=8$, $H_c=2$ (book values); at every sample the local model at the current operating point is extracted by the LPV interpretation and the QP is solved for both inputs (reflux $L$ and boilup $V$) at once, which handles the strong interaction and directionality of the column. The move suppression $\boldsymbol\Lambda=\mathrm{diag}(0.002,0.003)$ is ten times smaller than the book’s $\mathrm{diag}(0.02,0.03)$, which is also shown. The same controller with a single linear MIMO ARX model, identified from the same data, is the benchmark. Three experiments: the reference sequence of the book without disturbances; the same with unmeasured random step disturbances of the feed rate and composition (±10 %); and random set points over a wider range of impurities (0.003–0.018). The fuzzy model pays off when the operating point moves; under the feed disturbances, which the identification experiment did not contain, the linear controller is slightly better — the fuzzy model is only as good as the operating conditions it has seen. Simulated process (Skogestad’s column A).

- ![plot 01 distillation mpc](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_distillation_mpc_001.png)- ![plot 01 distillation mpc](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_distillation_mpc_002.png)```
fuzzy MPC                  RMSE y1, y2 = [0.00073 0.00046]
linear MPC                 RMSE y1, y2 = [0.00079 0.00053]
fuzzy MPC, book weights    RMSE y1, y2 = [0.00153 0.00116]
fuzzy MPC, disturbances    RMSE y1, y2 = [0.00146 0.00157]
linear MPC, disturbances   RMSE y1, y2 = [0.00119 0.00143]
fuzzy MPC, wide range      RMSE y1, y2 = [0.00104 0.00082]
linear MPC, wide range     RMSE y1, y2 = [0.00113 0.00099]

``````Python
import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.control import [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC), [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)
from fuzzymbc.datasets import [load_distillation_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_distillation_identification.html#fuzzymbc.datasets.load_distillation_identification)
from fuzzymbc.plotting import [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)
from fuzzymbc.processes import [DistillationColumn](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DistillationColumn.html#fuzzymbc.processes.DistillationColumn)

data = [load_distillation_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_distillation_identification.html#fuzzymbc.datasets.load_distillation_identification)()
cores = [0.0025, 0.005, 0.01, 0.0125]
ant = RuleAntecedent(
    [
        Partition.ruspini(cores, name="y1(k-1)"),
        Partition.ruspini(cores, name="y2(k-1)"),
    ]
)
fuzzy = FuzzyNARX(
    TSModel(antecedent=ant, antecedent_features=[0, 1], estimation="local"),
    na=2,
    nb=2,
)
fuzzy.fit(data.u, data.y)
always = RuleAntecedent(
    [
        Partition.trapezoids(
            [(-[np.inf](https://numpy.org/doc/stable/reference/constants.html#numpy.inf), -[np.inf](https://numpy.org/doc/stable/reference/constants.html#numpy.inf), [np.inf](https://numpy.org/doc/stable/reference/constants.html#numpy.inf), [np.inf](https://numpy.org/doc/stable/reference/constants.html#numpy.inf))], labels=["always"]
        )
    ]
)
linear = FuzzyNARX(
    TSModel(antecedent=always, antecedent_features=[0], estimation="global"),
    na=2,
    nb=2,
).fit(data.u, data.y)
r = data.setpoint
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(4)
dist = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
    [
        [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(1.0 + rng.uniform(-0.1, 0.1, 9), 90)[: len(r)],
        [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(0.5 * (1 + rng.uniform(-0.1, 0.1, 9)), 90)[: len(r)],
    ]
)
r_wide = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(
    [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
        [rng.uniform(0.003, 0.018, 16), rng.uniform(0.003, 0.018, 16)]
    ),
    50,
    axis=0,
)

# [snippet:mimo_mpc]
def controller(mdl, lam=(0.002, 0.003)):
    return [FuzzyMPC](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC)(
        mdl,
        hp1=2,
        hp2=8,
        hc=2,
        Q=1.0,
        lam=lam,
        linearization="lpv",
        imc=True,
        u_min=[0.5, 0.5],
        u_max=[6.0, 6.0],
        du_max=[0.5, 0.5],
    )

unmeasured = dict(disturbance=dist, measured_disturbance=False)
lam0 = (0.002, 0.003)
cases = {  # name: model, move suppression, reference, disturbances
    "fuzzy MPC": (fuzzy, lam0, r, {}),
    "linear MPC": (linear, lam0, r, {}),
    "fuzzy MPC, book weights": (fuzzy, (0.02, 0.03), r, {}),
    "fuzzy MPC, disturbances": (fuzzy, lam0, r, unmeasured),
    "linear MPC, disturbances": (linear, lam0, r, unmeasured),
    "fuzzy MPC, wide range": (fuzzy, lam0, r_wide, {}),
    "linear MPC, wide range": (linear, lam0, r_wide, {}),
}
runs = {}
for name, (mdl, lam, ref, kw) in cases.items():
    ctrl = controller(mdl, lam)
    runs[name] = [simulate_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.simulate_closed_loop.html#fuzzymbc.control.simulate_closed_loop)(
        [DistillationColumn](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DistillationColumn.html#fuzzymbc.processes.DistillationColumn)(), ctrl, ref, label=name, **kw
    )
    print(f"{name:26s} RMSE y1, y2 = {[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(runs[name].mse).round(5)}")
# [/snippet:mimo_mpc]

out = ["$y_1=1-x_D$", "$y_2=x_B$"]
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    [runs["fuzzy MPC"], runs["linear MPC"]],
    output_names=out,
    input_names=["L", "V"],
    time_unit="min",
)
axes[0].figure.tight_layout()
axes = [plot_closed_loop](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(
    [runs["fuzzy MPC, wide range"], runs["linear MPC, wide range"]],
    output_names=out,
    input_names=["L", "V"],
    time_unit="min",
)
axes[0].figure.tight_layout()
RESULTS = {
    f"ex55_rmse_{i}": [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(res.mse).round(6).tolist()
    for i, res in enumerate(runs.values())
}

```**Total running time of the script:** (2 minutes 5.025 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
