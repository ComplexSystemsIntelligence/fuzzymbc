r"""
Multivariable fuzzy MPC of a distillation column (book Example 5.5)
===================================================================

The MIMO TS model of Example 4.3 (16 rules on the two impurities,
second-order local 2 × 2 ARX models, locally estimated) is used in the
multivariable GPC with :math:`H_{p1}=2`, :math:`H_{p2}=8`, :math:`H_c=2`
(book values); at every sample the local model at the current operating
point is extracted by the LPV interpretation and the QP is solved for both
inputs (reflux :math:`L` and boilup :math:`V`) at once, which handles the
strong interaction and directionality of the column. The move suppression
:math:`\boldsymbol\Lambda=\mathrm{diag}(0.002,0.003)` is ten times smaller
than the book's :math:`\mathrm{diag}(0.02,0.03)`, which is also shown.
The same controller with a single linear MIMO ARX model, identified from
the same data, is the benchmark. Three experiments: the reference sequence
of the book without disturbances; the same with unmeasured random step
disturbances of the feed rate and composition (±10 %); and random set points
over a wider range of impurities (0.003–0.018). The fuzzy model pays off when
the operating point moves; under the feed disturbances, which the
identification experiment did not contain, the linear controller is
slightly better — the fuzzy model is only as good as the operating
conditions it has seen. Simulated process (Skogestad's column A).
"""

# %%
import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.control import FuzzyMPC, simulate_closed_loop
from fuzzymbc.datasets import load_distillation_identification
from fuzzymbc.plotting import plot_closed_loop
from fuzzymbc.processes import DistillationColumn

data = load_distillation_identification()
cores = [0.0025, 0.005, 0.01, 0.0125]
ant = RuleAntecedent([Partition.ruspini(cores, name="y1(k-1)"), Partition.ruspini(cores, name="y2(k-1)")])
fuzzy = FuzzyNARX(TSModel(antecedent=ant, antecedent_features=[0, 1], estimation="local"), na=2, nb=2)
fuzzy.fit(data.u, data.y)
always = RuleAntecedent([Partition.trapezoids([(-np.inf, -np.inf, np.inf, np.inf)], labels=["always"])])
linear = FuzzyNARX(TSModel(antecedent=always, antecedent_features=[0], estimation="global"), na=2, nb=2).fit(data.u,
                                                                                                            data.y)
r = data.setpoint
rng = np.random.default_rng(4)
dist = np.column_stack([np.repeat(1.0 + rng.uniform(-0.1, 0.1, 9), 90)[:len(r)],
                        np.repeat(0.5 * (1 + rng.uniform(-0.1, 0.1, 9)), 90)[:len(r)]])
r_wide = np.repeat(np.column_stack([rng.uniform(0.003, 0.018, 16), rng.uniform(0.003, 0.018, 16)]), 50, axis=0)

# [snippet:mimo_mpc]
def controller(model, lam=(0.002, 0.003)):
    return FuzzyMPC(model, hp1=2, hp2=8, hc=2, Q=1.0, lam=lam, linearization="lpv", imc=True,
                    u_min=[0.5, 0.5], u_max=[6.0, 6.0], du_max=[0.5, 0.5])


runs = {
    "fuzzy MPC": simulate_closed_loop(DistillationColumn(), controller(fuzzy), r, label="fuzzy MPC"),
    "linear MPC": simulate_closed_loop(DistillationColumn(), controller(linear), r, label="linear MPC"),
    "fuzzy MPC, book weights": simulate_closed_loop(DistillationColumn(), controller(fuzzy, (0.02, 0.03)), r,
                                                    label="fuzzy MPC, book weights"),
    "fuzzy MPC, disturbances": simulate_closed_loop(DistillationColumn(), controller(fuzzy), r, disturbance=dist,
                                                    measured_disturbance=False, label="fuzzy MPC, disturbed"),
    "linear MPC, disturbances": simulate_closed_loop(DistillationColumn(), controller(linear), r, disturbance=dist,
                                                     measured_disturbance=False, label="linear MPC, disturbed"),
    "fuzzy MPC, wide range": simulate_closed_loop(DistillationColumn(), controller(fuzzy), r_wide,
                                                  label="fuzzy MPC, wide range"),
    "linear MPC, wide range": simulate_closed_loop(DistillationColumn(), controller(linear), r_wide,
                                                   label="linear MPC, wide range"),
}
for name, res in runs.items():
    print(f"{name:26s} RMSE y1, y2 = {np.sqrt(res.mse).round(5)}")
# [/snippet:mimo_mpc]

out = ["$y_1=1-x_D$", "$y_2=x_B$"]
axes = plot_closed_loop([runs["fuzzy MPC"], runs["linear MPC"]], output_names=out, input_names=["L", "V"],
                        time_unit="min")
axes[0].figure.tight_layout()
axes = plot_closed_loop([runs["fuzzy MPC, wide range"], runs["linear MPC, wide range"]], output_names=out,
                        input_names=["L", "V"], time_unit="min")
axes[0].figure.tight_layout()
RESULTS = {f"ex55_rmse_{i}": np.sqrt(res.mse).round(6).tolist() for i, res in enumerate(runs.values())}
