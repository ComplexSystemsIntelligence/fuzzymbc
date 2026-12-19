r"""
MIMO TS model of a high-purity distillation column (book Example 4.3)
=====================================================================

The column of Appendix A.3 (Skogestad's column A, LV configuration) is a
strongly nonlinear, ill-conditioned 2 × 2 process. Its gain changes with the
product impurities, so the rules are defined on the top and bottom
impurities :math:`y_1(k-1)=1-x_D` and :math:`y_2(k-1)=x_B`, four triangular
sets on each with cores :math:`\{0.0025,0.005,0.01,0.0125\}` (16 rules):

.. math::
    R_{i_1,i_2}:\ \text{if } y_1(k-1) \text{ is } A_{1,i_1} \text{ and } y_2(k-1) \text{ is } A_{2,i_2}
    \text{ then } \mathbf y(k)=\sum_{j=1}^{2}\mathbf A_j^{i_1i_2}\mathbf y(k-j)
    +\sum_{j=1}^{2}\mathbf B_j^{i_1i_2}\mathbf u(k-j)+\mathbf c^{i_1i_2}.

Open-loop experiments excite only the high-gain direction of the column, so
the book designed a closed-loop experiment with randomly changing set
points of two PI loops (10 000 samples, 2 min). The local MIMO ARX models
are estimated by local weighted least squares from these data (simulated
by the original MATLAB code), and the model is validated in free run on new
data simulated with :class:`~fuzzymbc.processes.DistillationColumn`.

The local estimates reproduce the coefficients of the book's MATLAB model
(``fmodel.mat``) to five digits (a regression test of the package). The
second-order local models of the book (:math:`n_a=n_b=2`) predict best in
free run; three of the sixteen local models are unstable — rules at the
corners of the grid that the closed-loop experiment hardly visits — which
the local stability analysis (:func:`~fuzzymbc.analysis.rule_poles`) reveals
and which prior-knowledge constraints (Chapter 4) would remove. First-order
local models are shown for comparison.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.analysis import rule_poles
from fuzzymbc.datasets import load_distillation_identification
from fuzzymbc.plotting import PALETTE, tag_data_source
from fuzzymbc.processes import DistillationColumn

data = load_distillation_identification()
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
    n_unstable = int((~rule_poles(m)["stable"]).sum())
    print(
        f"na = nb = {order}: one-step R2 = {r2:.6f}, "
        f"unstable local models: {n_unstable} of 16"
    )
model = models[2]
# [/snippet:mimo]

# [snippet:gains]
# static gain matrix of every local model: K = (I - A1 - A2)^-1 (B1 + B2)
stable = rule_poles(model)["stable"].to_numpy()
cond = []
for i, C in enumerate(model.model_.coef_):
    A = C[:, 0:2] + C[:, 2:4]  # y1, y2 at k-1 and k-2
    B = C[:, 4:6] + C[:, 6:8]  # L, V at k-1 and k-2
    K = np.linalg.solve(np.eye(2) - A, B)
    sv = np.linalg.svd(K, compute_uv=False)
    if stable[i]:
        cond.append((i, sv[0], sv[1], sv[0] / sv[1]))
        print(
            f"rule {i:2d}: singular values {sv[0]:.2e}, {sv[1]:.2e}, "
            f"condition {sv[0] / sv[1]:6.1f}"
        )
# [/snippet:gains]

col = DistillationColumn()
rng = np.random.default_rng(5)
T = 400
du = np.repeat(rng.uniform(-1, 1, (T // 25, 2)), 25, axis=0)
u_val = col.u0 + 0.02 * du @ np.array(
    [[1.0, 1.0], [0.4, -0.4]]
)  # both gain directions
y_val = col.simulate(u_val)
sims = {order: m.simulate(u_val, y_val[:2]) for order, m in models.items()}
rmses = {
    order: np.sqrt(np.mean((ys - y_val) ** 2, axis=0))
    for order, ys in sims.items()
}
y_sim, rmse = sims[2], rmses[2]
print(
    "free-run RMSE (y1, y2):",
    {k: v.round(5).tolist() for k, v in rmses.items()},
)

t = np.arange(T) * col.dt
fig, axes = plt.subplots(4, 1, figsize=(8, 6.4), sharex=True)
for o in range(2):
    axes[o].plot(t, y_val[:, o], color="black", lw=1.0, label="process")
    axes[o].plot(
        t,
        sims[1][:, o],
        color=PALETTE[1],
        ls=":",
        lw=1.0,
        label="$n_a=n_b=1$ (free run)",
    )
    axes[o].plot(
        t,
        sims[2][:, o],
        color=PALETTE[0],
        ls="--",
        lw=1.0,
        label="$n_a=n_b=2$ (free run)",
    )
    axes[o].set_ylabel(["$y_1=1-x_D$", "$y_2=x_B$"][o])
    axes[o].legend(fontsize=7, frameon=False, loc="upper right")
tag_data_source(axes[0], measured=False, loc="upper left")
for i in range(2):
    axes[2 + i].step(
        t, u_val[:, i], where="post", color=PALETTE[2 + i], lw=0.9
    )
    axes[2 + i].set_ylabel(["L", "V"][i])
axes[-1].set_xlabel("time [min]")
fig.tight_layout()

fig2, ax = plt.subplots(figsize=(5, 4))
ax.plot(
    data.y[:, 0],
    data.y[:, 1],
    ".",
    ms=1,
    color=PALETTE[5],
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
    "ex43_unstable2": int((~rule_poles(models[2])["stable"]).sum()),
    "ex43_unstable1": int((~rule_poles(models[1])["stable"]).sum()),
    "ex43_cond_min": float(min(c[3] for c in cond)),
    "ex43_cond_max": float(max(c[3] for c in cond)),
    "ex43_sv1_min": float(min(c[2] for c in cond)),
    "ex43_sv1_max": float(max(c[2] for c in cond)),
}
