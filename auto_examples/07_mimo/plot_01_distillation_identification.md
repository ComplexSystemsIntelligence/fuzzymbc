> The column of Appendix A.3 (Skogestad’s column A, LV configuration) is a strongly nonlinear, ill-conditioned 2 × 2 process.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/07_mimo/plot_01_distillation_identification.html

# MIMO TS model of a high-purity distillation column (book Example 4.3)

The column of Appendix A.3 (Skogestad’s column A, LV configuration) is a strongly nonlinear, ill-conditioned 2 × 2 process. Its gain changes with the product impurities, so the rules are defined on the top and bottom impurities $y_1(k-1)=1-x_D$ and $y_2(k-1)=x_B$, four triangular sets on each with cores $\{0.0025,0.005,0.01,0.0125\}$ (16 rules):

$$
R_{i_1,i_2}:\ \text{if } y_1(k-1) \text{ is } A_{1,i_1} \text{ and } y_2(k-1) \text{ is } A_{2,i_2}
\text{ then } \mathbf y(k)=\sum_{j=1}^{2}\mathbf A_j^{i_1i_2}\mathbf y(k-j)
+\sum_{j=1}^{2}\mathbf B_j^{i_1i_2}\mathbf u(k-j)+\mathbf c^{i_1i_2}.
$$

Open-loop experiments excite only the high-gain direction of the column, so the book designed a closed-loop experiment with randomly changing set points of two PI loops (10 000 samples, 2 min). The local MIMO ARX models are estimated by local weighted least squares from these data (simulated by the original MATLAB code), and the model is validated in free run on new data simulated with [`DistillationColumn`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DistillationColumn.html#fuzzymbc.processes.DistillationColumn).

The local estimates reproduce the coefficients of the book’s MATLAB model (`fmodel.mat`) to five digits (a regression test of the package). The second-order local models of the book ($n_a=n_b=2$) predict best in free run; three of the sixteen local models are unstable — rules at the corners of the grid that the closed-loop experiment hardly visits — which the local stability analysis ([`rule_poles()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.rule_poles.html#fuzzymbc.analysis.rule_poles)) reveals and which prior-knowledge constraints (Chapter 4) would remove. First-order local models are shown for comparison.

- ![plot 01 distillation identification](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_distillation_identification_001.png)- ![plot 01 distillation identification](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_01_distillation_identification_002.png)```
na = nb = 2: one-step R2 = 0.999977, unstable local models: 3 of 16
na = nb = 1: one-step R2 = 0.999820, unstable local models: 0 of 16
rule  0: singular values 1.28e+00, 3.71e-03, condition  345.5
rule  2: singular values 2.07e+00, 4.13e-03, condition  499.9
rule  3: singular values 1.73e+00, 3.67e-03, condition  470.3
rule  4: singular values 1.22e+00, 3.33e-03, condition  366.1
rule  7: singular values 2.36e+00, 9.04e-03, condition  260.6
rule  8: singular values 1.81e+00, 2.75e-03, condition  657.2
rule  9: singular values 1.86e+00, 6.61e-03, condition  281.1
rule 10: singular values 2.06e+00, 1.13e-02, condition  182.7
rule 11: singular values 2.34e+00, 1.17e-02, condition  199.8
rule 12: singular values 1.59e+00, 3.42e-03, condition  464.2
rule 13: singular values 1.89e+00, 8.71e-03, condition  217.3
rule 14: singular values 1.26e+00, 1.80e-02, condition   70.3
rule 15: singular values 8.57e+00, 2.08e-02, condition  412.7
free-run RMSE (y1, y2): {2: [0.00017, 0.00026], 1: [0.00051, 0.00052]}

``````Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.analysis import [rule_poles](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.rule_poles.html#fuzzymbc.analysis.rule_poles)
from fuzzymbc.datasets import [load_distillation_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_distillation_identification.html#fuzzymbc.datasets.load_distillation_identification)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)
from fuzzymbc.processes import [DistillationColumn](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DistillationColumn.html#fuzzymbc.processes.DistillationColumn)

data = [load_distillation_identification](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_distillation_identification.html#fuzzymbc.datasets.load_distillation_identification)()
# [snippet:mimo]
cores = [0.0025, 0.005, 0.01, 0.0125]
parts = [Partition.ruspini(cores, name=f"y{o}(k-1)") for o in (1, 2)]
ts = TSModel(
    RuleAntecedent(parts), antecedent_features=[0, 1], estimation="local"
)
names = dict(output_names=["y1", "y2"], input_names=["L", "V"])
models = {}
for order in (2, 1):
    m = FuzzyNARX(ts, na=order, nb=order, nk=1, **names)
    models[order] = m.fit(data.u, data.y)
    r2 = m.score(data.u[:2000], data.y[:2000], mode="prediction")
    n_unstable = int((~[rule_poles](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.rule_poles.html#fuzzymbc.analysis.rule_poles)(m)["stable"]).sum())
    print(
        f"na = nb = {order}: one-step R2 = {r2:.6f}, "
        f"unstable local models: {n_unstable} of 16"
    )
model = models[2]
# [/snippet:mimo]

# [snippet:gains]
# static gain matrix of every local model: K = (I - A1 - A2)^-1 (B1 + B2)
stable = [rule_poles](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.rule_poles.html#fuzzymbc.analysis.rule_poles)(model)["stable"].to_numpy()
cond = 
for i, C in enumerate(model.model_.coef_):
    A = C[:, 0:2] + C[:, 2:4]  # y1, y2 at k-1 and k-2
    B = C[:, 4:6] + C[:, 6:8]  # L, V at k-1 and k-2
    K = [np.linalg.solve](https://numpy.org/doc/stable/reference/generated/numpy.linalg.solve.html#numpy.linalg.solve)([np.eye](https://numpy.org/doc/stable/reference/generated/numpy.eye.html#numpy.eye)(2) - A, B)
    sv = [np.linalg.svd](https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html#numpy.linalg.svd)(K, compute_uv=False)
    if stable[i]:
        cond.append((i, sv[0], sv[1], sv[0] / sv[1]))
        print(
            f"rule {i:2d}: singular values {sv[0]:.2e}, {sv[1]:.2e}, "
            f"condition {sv[0] / sv[1]:6.1f}"
        )
# [/snippet:gains]

col = [DistillationColumn](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DistillationColumn.html#fuzzymbc.processes.DistillationColumn)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(5)
T = 400
du = [np.repeat](https://numpy.org/doc/stable/reference/generated/numpy.repeat.html#numpy.repeat)(rng.uniform(-1, 1, (T // 25, 2)), 25, axis=0)
u_val = col.u0 + 0.02 * du @ [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [[1.0, 1.0], [0.4, -0.4]]
)  # both gain directions
y_val = col.simulate(u_val)
sims = {order: m.simulate(u_val, y_val[:2]) for order, m in models.items()}
rmses = {
    order: [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ys - y_val) ** 2, axis=0))
    for order, ys in sims.items()
}
y_sim, rmse = sims[2], rmses[2]
print(
    "free-run RMSE (y1, y2):",
    {k: v.round(5).tolist() for k, v in rmses.items()},
)

t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(T) * col.dt
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(4, 1, figsize=(8, 6.4), sharex=True)
for o in range(2):
    axes[o].plot(t, y_val[:, o], color="black", lw=1.0, label="process")
    axes[o].plot(
        t,
        sims[1][:, o],
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1],
        ls=":",
        lw=1.0,
        label="$n_a=n_b=1$ (free run)",
    )
    axes[o].plot(
        t,
        sims[2][:, o],
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0],
        ls="--",
        lw=1.0,
        label="$n_a=n_b=2$ (free run)",
    )
    axes[o].set_ylabel(["$y_1=1-x_D$", "$y_2=x_B$"][o])
    axes[o].legend(fontsize=7, frameon=False, loc="upper right")
[tag_data_source](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(axes[0], measured=False, loc="upper left")
for i in range(2):
    axes[2 + i].step(
        t, u_val[:, i], where="post", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[2 + i], lw=0.9
    )
    axes[2 + i].set_ylabel(["L", "V"][i])
axes[-1].set_xlabel("time [min]")
fig.tight_layout()

fig2, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(5, 4))
ax.plot(
    data.y[:, 0],
    data.y[:, 1],
    ".",
    ms=1,
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[5],
    alpha=0.4,
    label="closed-loop experiment",
)
for c in cores:
    ax.axvline(c, color="#999999", lw=0.6)
    ax.axhline(c, color="#999999", lw=0.6)
ax.set_xlabel("top impurity $y_1$")
ax.set_ylabel("bottom impurity $y_2$")
ax.set_xlim(0, 0.03)
ax.set_ylim(0, 0.03)
ax.legend(fontsize=7, frameon=False)
fig2.tight_layout()
RESULTS = {
    "ex43_rmse1": rmses[1].tolist(),
    "ex43_rmse2": rmses[2].tolist(),
    "ex43_unstable2": int((~[rule_poles](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.rule_poles.html#fuzzymbc.analysis.rule_poles)(models[2])["stable"]).sum()),
    "ex43_unstable1": int((~[rule_poles](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.rule_poles.html#fuzzymbc.analysis.rule_poles)(models[1])["stable"]).sum()),
    "ex43_cond_min": float(min(c[3] for c in cond)),
    "ex43_cond_max": float(max(c[3] for c in cond)),
    "ex43_sv1_min": float(min(c[2] for c in cond)),
    "ex43_sv1_max": float(max(c[2] for c in cond)),
}

```**Total running time of the script:** (0 minutes 3.885 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
