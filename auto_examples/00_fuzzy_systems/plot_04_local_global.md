> The consequents of a Takagi–Sugeno model can be estimated in two ways (Abonyi and Babuška, 2000). Global least squares minimizes the error of the model output;

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_04_local_global.html

# Local and global interpretation of Takagi–Sugeno models

The consequents of a Takagi–Sugeno model can be estimated in two ways (Abonyi and Babuška, 2000). *Global* least squares minimizes the error of the model output; the local models are then only building blocks, and a rule may be far from the behavior of the system in its region. *Local* (weighted) least squares fits every rule to the data of its own region; each local model then approximates the local linearization of the system, at the price of a somewhat larger output error.

The same distinction decides how the model may be *linearized*: the exact derivative of the model output (Taylor expansion, global interpretation) or the interpolated local models (LPV, local interpretation). The figure compares the local models with the true tangents of $y=\sin(x)+0.1x^2$ at the rule centers, and the two derivatives with the true derivative.

![(a) local estimation: local models (solid) vs tangents (dotted), (b) global estimation: local models (solid) vs tangents (dotted), (c) derivative of the local model, (d) derivative of the global model](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_04_local_global_001.png)

```
local  output RMSE 0.0580, slope error 0.139
global output RMSE 0.0052, slope error 0.606
{'lg_rmse_local': 0.05799482507922337, 'lg_slope_local': 0.1393928297227602, 'lg_deriv_local_taylor': 0.1306405910421249, 'lg_deriv_local_lpv': 0.2713307418850421, 'lg_rmse_global': 0.005244589508290142, 'lg_slope_global': 0.6064193753226564, 'lg_deriv_global_taylor': 0.034409000663251844, 'lg_deriv_global_lpv': 0.614322839469958}

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.fuzzy import LinguisticVariable
from fuzzymbc.membership import [RuleAntecedent](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.RuleAntecedent.html#fuzzymbc.membership.RuleAntecedent)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)

def f(x):
    return [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(x) + 0.1 * x**2

def df(x):
    return [np.cos](https://numpy.org/doc/stable/reference/generated/numpy.cos.html#numpy.cos)(x) + 0.2 * x

rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(1)
x = [np.sort](https://numpy.org/doc/stable/reference/generated/numpy.sort.html#numpy.sort)(rng.uniform(-3, 3, 400))
y = f(x) + 0.02 * rng.standard_normal(x.size)
X = x[:, None]
grid = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-3, 3, 301)[:, None]

# [snippet:localglobal]
centers = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-3, 3, 7)
ant = [RuleAntecedent](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.RuleAntecedent.html#fuzzymbc.membership.RuleAntecedent)(
    [LinguisticVariable.gaussian("x", centers, 0.6)]
)  # overlapping rules
models = {
    est: TSModel(antecedent=ant, estimation=est).fit(X, y)
    for est in ("local", "global")
}
for est, m in models.items():
    rmse = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((m.predict(grid) - f(grid[:, 0])) ** 2))
    slope_err = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(
        [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((m.coef_[1:-1, 0, 0] - df(centers[1:-1])) ** 2)
    )  # inner rules
    print(f"{est:6s} output RMSE {rmse:.4f}, slope error {slope_err:.3f}")
# [/snippet:localglobal]

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 2, figsize=(10, 6), sharex=True)
for col, (est, m) in enumerate(models.items()):
    ax = axes[0, col]
    ax.plot(x, y, ".", color="#bbbbbb", ms=2)
    ax.plot(grid, f(grid[:, 0]), color="black", lw=2.2, alpha=0.25)
    ax.plot(
        grid, m.predict(grid), color="black", lw=1.4, label="model output"
    )
    for i, c in enumerate(centers):
        seg = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(c - 0.6, c + 0.6, 20)
        ax.plot(
            seg,
            m.coef_[i, 0, 0] * seg + m.intercept_[i, 0],
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[i % len([PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE))],
            lw=1.4,
        )
        ax.plot(
            seg,
            df(c) * (seg - c) + f(c),
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[i % len([PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE))],
            lw=0.8,
            ls=":",
        )
    ax.set_ylim(-1.8, 2.2)
    ax.set_title(
        f"({'ab'[col]}) {est} estimation: local models (solid) vs tangents (dotted)",
        fontsize=9,
    )
    ax.set_ylabel("y")
    ax = axes[1, col]
    ax.plot(
        grid,
        df(grid[:, 0]),
        color="black",
        lw=2.2,
        alpha=0.3,
        label="true derivative",
    )
    ax.plot(
        grid,
        m.jacobian(grid, "taylor")[:, 0, 0],
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0],
        lw=1.3,
        label="Taylor (global)",
    )
    ax.plot(
        grid,
        m.jacobian(grid, "lpv")[:, 0, 0],
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[1],
        lw=1.3,
        ls="--",
        label="LPV (local)",
    )
    ax.set_title(f"({'cd'[col]}) derivative of the {est} model", fontsize=9)
    ax.set_xlabel("x")
    ax.set_ylabel("dy/dx")
    ax.legend(fontsize=7)
fig.tight_layout()

RESULTS = {}
for est, m in models.items():
    RESULTS[f"lg_rmse_{est}"] = float(
        [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((m.predict(grid) - f(grid[:, 0])) ** 2))
    )
    RESULTS[f"lg_slope_{est}"] = float(
        [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((m.coef_[1:-1, 0, 0] - df(centers[1:-1])) ** 2))
    )
    for meth in ("taylor", "lpv"):
        RESULTS[f"lg_deriv_{est}_{meth}"] = float(
            [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(
                [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
                    (m.jacobian(grid, meth)[:, 0, 0] - df(grid[:, 0])) ** 2
                )
            )
        )
print(RESULTS)

```

**Total running time of the script:** (0 minutes 0.390 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
