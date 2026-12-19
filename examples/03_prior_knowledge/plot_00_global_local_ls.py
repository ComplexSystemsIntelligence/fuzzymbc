r"""
Global and local least squares for a fuzzy model, by hand and with the package
==============================================================================

The consequents of a Takagi–Sugeno model with fixed antecedents are linear in
their parameters, so they are estimated by least squares. Two objectives are
possible. *Global* least squares fits the output of the whole model,
:math:`\min\|\mathbf y-\boldsymbol\Phi_g\boldsymbol\theta\|^2`, with the
regression matrix :math:`\boldsymbol\Phi_g=[\beta_1\mathbf X_e\ \cdots\ \beta_c\mathbf X_e]`.
*Local* (weighted) least squares fits every rule to the data of its own region,
:math:`\min\sum_k\beta_i(k)(y(k)-\mathbf x_e(k)^T\boldsymbol\theta_i)^2` for each
rule separately.

The example computes both estimates directly from these formulas with NumPy,
checks them against :class:`~fuzzymbc.TSModel`, and compares the results for
:math:`y=2\tanh x+0.3x` with four rules on a Ruspini partition: the global
model fits better, the local model has rules that are the local
linearizations of the function.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.fuzzy import LinguisticVariable
from fuzzymbc.membership import RuleAntecedent
from fuzzymbc.plotting import PALETTE


def f(x):
    return 2 * np.tanh(x) + 0.3 * x


def df(x):
    return 2 / np.cosh(x) ** 2 + 0.3


rng = np.random.default_rng(4)
x = np.sort(rng.uniform(-3, 3, 300))
y = f(x) + 0.05 * rng.standard_normal(x.size)

# [snippet:byhand]
peaks = np.array([-3.0, -1.0, 1.0, 3.0])
var = LinguisticVariable.ruspini("x", peaks)
B = var.membership(x)  # N x c degrees beta_i(k)
Xe = np.column_stack([x, np.ones_like(x)])  # regressor [x, 1]
# global LS: one regression, weighted regressors
Phi_g = np.hstack([B[:, [i]] * Xe for i in range(len(peaks))])
theta_g = np.linalg.lstsq(Phi_g, y, rcond=None)[0].reshape(-1, 2)
# local LS: one weighted regression per rule
theta_l = np.array(
    [
        np.linalg.lstsq(
            Xe * np.sqrt(B[:, [i]]), y * np.sqrt(B[:, i]), rcond=None
        )[0]
        for i in range(len(peaks))
    ]
)
print("slopes, global:", np.round(theta_g[:, 0], 2))
print("slopes, local: ", np.round(theta_l[:, 0], 2))
print("tangents:      ", np.round(df(peaks), 2))
# [/snippet:byhand]

# [snippet:package]
ant = RuleAntecedent([var])
models = {
    est: TSModel(antecedent=ant, estimation=est).fit(x[:, None], y)
    for est in ("global", "local")
}
for est, theta in (("global", theta_g), ("local", theta_l)):
    m = models[est]
    same = np.allclose(m.coef_[:, 0, 0], theta[:, 0]) and np.allclose(
        m.intercept_[:, 0], theta[:, 1]
    )
    rmse = np.sqrt(np.mean((m.predict(x[:, None]) - y) ** 2))
    print(f"{est}: same as by hand: {same}, output RMSE {rmse:.4f}")
# [/snippet:package]

grid = np.linspace(-3, 3, 301)
fig, axes = plt.subplots(1, 3, figsize=(11, 3.3))
axes[0].plot(grid, var.membership(grid), lw=1.4)
axes[0].set_title("(a) normalized degrees of fulfillment", fontsize=9)
axes[0].set_xlabel("x")
for col, est in enumerate(("global", "local")):
    ax = axes[col + 1]
    m = models[est]
    ax.plot(x, y, ".", color="#bbbbbb", ms=2)
    ax.plot(
        grid,
        m.predict(grid[:, None]),
        color="black",
        lw=1.4,
        label="model output",
    )
    for i, c in enumerate(peaks):
        seg = np.linspace(c - 1.2, c + 1.2, 10)
        ax.plot(
            seg,
            m.coef_[i, 0, 0] * seg + m.intercept_[i, 0],
            color=PALETTE[i],
            lw=1.4,
        )
        ax.plot(
            seg, df(c) * (seg - c) + f(c), color=PALETTE[i], lw=0.8, ls=":"
        )
    ax.set_ylim(-4, 4)
    ax.set_xlabel("x")
    ax.set_title(
        f"({'bc'[col]}) {est} least squares: rules (solid), tangents (dotted)",
        fontsize=9,
    )
fig.tight_layout()

RESULTS = {}
for est, theta in (("global", theta_g), ("local", theta_l)):
    m = models[est]
    RESULTS[f"gl_rmse_{est}"] = float(
        np.sqrt(np.mean((m.predict(grid[:, None]) - f(grid)) ** 2))
    )
    RESULTS[f"gl_slope_{est}"] = float(
        np.sqrt(np.mean((theta[:, 0] - df(peaks)) ** 2))
    )
