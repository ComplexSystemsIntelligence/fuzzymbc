> Fuzzy models are universal approximators: with enough rules they fit any continuous function. A model for control has a second requirement, however: its rules should remain readable local models.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_08_accuracy_interpretability.html

# Accuracy and interpretability: how many rules?

Fuzzy models are universal approximators: with enough rules they fit any continuous function. A model for control has a second requirement, however: its rules should remain readable local models. The two goals pull in different directions.

The example fits first-order Takagi–Sugeno models with 3 to 15 Gaussian rules to noisy samples of $y=\sin(x)+0.1x^2$, once by global and once by local least squares, and measures two things: the error of the model output on a fine grid, and the error of the slopes of the local models against the true tangents at the rule centers. The globally estimated model is accurate already with three wide rules, but the slopes of its rules drift further from the tangents as rules are added, because neighboring rules compensate each other. The locally estimated model needs more rules for the same accuracy, but with every added rule its local models come closer to the tangents. With enough rules, local estimation gives a model that is both accurate and readable; global estimation with many rules gives an accurate model whose rules mean nothing.

![(a) accuracy, (b) meaning of the rules, (c) 15 global rules: accurate, unreadable](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_08_accuracy_interpretability_001.png)

```
 3 rules, local : output RMSE 0.3905, slope error 0.558
 3 rules, global: output RMSE 0.0045, slope error 0.295
 5 rules, local : output RMSE 0.1629, slope error 0.224
 5 rules, global: output RMSE 0.0034, slope error 0.300
 7 rules, local : output RMSE 0.0576, slope error 0.142
 7 rules, global: output RMSE 0.0042, slope error 0.324
 9 rules, local : output RMSE 0.0238, slope error 0.088
 9 rules, global: output RMSE 0.0043, slope error 0.426
11 rules, local : output RMSE 0.0118, slope error 0.058
11 rules, global: output RMSE 0.0054, slope error 1.200
15 rules, local : output RMSE 0.0048, slope error 0.029
15 rules, global: output RMSE 0.0061, slope error 1.771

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

rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3)
x = [np.sort](https://numpy.org/doc/stable/reference/generated/numpy.sort.html#numpy.sort)(rng.uniform(-3, 3, 400))
y = f(x) + 0.02 * rng.standard_normal(x.size)
X = x[:, None]
grid = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-3, 3, 301)[:, None]

# [snippet:howmany]
results = {"local": , "global": }
counts = [3, 5, 7, 9, 11, 15]
for c in counts:
    centers = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-3, 3, c)
    sigma = 0.6 * (centers[1] - centers[0])  # overlap grows with c
    ant = [RuleAntecedent](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.RuleAntecedent.html#fuzzymbc.membership.RuleAntecedent)([LinguisticVariable.gaussian("x", centers, sigma)])
    for est in ("local", "global"):
        m = TSModel(antecedent=ant, estimation=est).fit(X, y)
        rmse = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((m.predict(grid) - f(grid[:, 0])) ** 2))
        slope = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(
            [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((m.coef_[1:-1, 0, 0] - df(centers[1:-1])) ** 2)
        )
        results[est].append((rmse, slope))
        print(
            f"{c:2d} rules, {est:6s}: output RMSE {rmse:.4f}, "
            f"slope error {slope:.3f}"
        )
# [/snippet:howmany]

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 3, figsize=(11, 3.3))
for k, est in enumerate(("local", "global")):
    r = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(results[est])
    axes[0].semilogy(
        counts, r[:, 0], "o-", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[k], label=f"{est} estimation"
    )
    axes[1].plot(
        counts, r[:, 1], "o-", color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[k], label=f"{est} estimation"
    )
axes[0].set_xlabel("number of rules")
axes[0].set_ylabel("output RMSE")
axes[0].set_title("(a) accuracy", fontsize=9)
axes[0].legend(fontsize=7)
axes[1].set_xlabel("number of rules")
axes[1].set_ylabel("slope error of the rules")
axes[1].set_title("(b) meaning of the rules", fontsize=9)
centers = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-3, 3, 15)
ant = [RuleAntecedent](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.RuleAntecedent.html#fuzzymbc.membership.RuleAntecedent)(
    [
        LinguisticVariable.gaussian(
            "x", centers, 0.6 * (centers[1] - centers[0])
        )
    ]
)
mg = TSModel(antecedent=ant, estimation="global").fit(X, y)
ax = axes[2]
ax.plot(grid, f(grid[:, 0]), color="black", lw=2.2, alpha=0.3)
ax.plot(grid, mg.predict(grid), color="black", lw=1.2)
for i, c in enumerate(centers):
    seg = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(c - 0.3, c + 0.3, 10)
    ax.plot(
        seg,
        mg.coef_[i, 0, 0] * seg + mg.intercept_[i, 0],
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[i % len([PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE))],
        lw=1.3,
    )
ax.set_ylim(-2.5, 3)
ax.set_xlabel("x")
ax.set_title("(c) 15 global rules: accurate, unreadable", fontsize=9)
fig.tight_layout()

RESULTS = {}
for est in ("local", "global"):
    for c, (rmse, slope) in zip(counts, results[est]):
        RESULTS[f"acc_{est}_{c}_rmse"] = float(rmse)
        RESULTS[f"acc_{est}_{c}_slope"] = float(slope)

```

**Total running time of the script:** (0 minutes 0.311 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
