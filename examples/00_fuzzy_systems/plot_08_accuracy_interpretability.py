r"""
Accuracy and interpretability: how many rules?
==============================================

Fuzzy models are universal approximators: with enough rules they fit any
continuous function. A model for control has a second requirement, however:
its rules should remain readable local models. The two goals pull in
different directions.

The example fits first-order Takagi–Sugeno models with 3 to 15 Gaussian
rules to noisy samples of :math:`y=\sin(x)+0.1x^2`, once by global and once
by local least squares, and measures two things: the error of the model
output on a fine grid, and the error of the slopes of the local models
against the true tangents at the rule centers. The globally estimated model is accurate
already with three wide rules, but the slopes of its rules drift further from
the tangents as rules are added, because neighboring rules compensate each
other. The locally estimated model needs more rules for the same accuracy,
but with every added rule its local models come closer to the tangents. With
enough rules, local estimation gives a model that is both accurate and
readable; global estimation with many rules gives an accurate model whose
rules mean nothing.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.fuzzy import LinguisticVariable
from fuzzymbc.membership import RuleAntecedent
from fuzzymbc.plotting import PALETTE


def f(x):
    return np.sin(x) + 0.1 * x**2


def df(x):
    return np.cos(x) + 0.2 * x


rng = np.random.default_rng(3)
x = np.sort(rng.uniform(-3, 3, 400))
y = f(x) + 0.02 * rng.standard_normal(x.size)
X = x[:, None]
grid = np.linspace(-3, 3, 301)[:, None]

# [snippet:howmany]
results = {"local": [], "global": []}
counts = [3, 5, 7, 9, 11, 15]
for c in counts:
    centers = np.linspace(-3, 3, c)
    sigma = 0.6 * (centers[1] - centers[0])  # overlap grows with c
    ant = RuleAntecedent([LinguisticVariable.gaussian("x", centers, sigma)])
    for est in ("local", "global"):
        m = TSModel(antecedent=ant, estimation=est).fit(X, y)
        rmse = np.sqrt(np.mean((m.predict(grid) - f(grid[:, 0])) ** 2))
        slope = np.sqrt(
            np.mean((m.coef_[1:-1, 0, 0] - df(centers[1:-1])) ** 2)
        )
        results[est].append((rmse, slope))
        print(
            f"{c:2d} rules, {est:6s}: output RMSE {rmse:.4f}, "
            f"slope error {slope:.3f}"
        )
# [/snippet:howmany]

fig, axes = plt.subplots(1, 3, figsize=(11, 3.3))
for k, est in enumerate(("local", "global")):
    r = np.array(results[est])
    axes[0].semilogy(
        counts, r[:, 0], "o-", color=PALETTE[k], label=f"{est} estimation"
    )
    axes[1].plot(
        counts, r[:, 1], "o-", color=PALETTE[k], label=f"{est} estimation"
    )
axes[0].set_xlabel("number of rules")
axes[0].set_ylabel("output RMSE")
axes[0].set_title("(a) accuracy", fontsize=9)
axes[0].legend(fontsize=7)
axes[1].set_xlabel("number of rules")
axes[1].set_ylabel("slope error of the rules")
axes[1].set_title("(b) meaning of the rules", fontsize=9)
centers = np.linspace(-3, 3, 15)
ant = RuleAntecedent(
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
    seg = np.linspace(c - 0.3, c + 0.3, 10)
    ax.plot(
        seg,
        mg.coef_[i, 0, 0] * seg + mg.intercept_[i, 0],
        color=PALETTE[i % len(PALETTE)],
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
