> The data of y=2tanh x+0.3x are clustered in the product space [x, y]. Fuzzy c-means, written out in a few lines, finds round clusters: their centers lie on the curve, but the clusters say nothing about its local slope.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_05_clusters_to_rules.html

# From fuzzy clusters to fuzzy rules

The data of $y=2\tanh x+0.3x$ are clustered in the product space $[x,\ y]$. Fuzzy c-means, written out in a few lines, finds round clusters: their centers lie on the curve, but the clusters say nothing about its local slope. The Gustafson–Kessel algorithm adapts a norm-inducing matrix to every cluster and finds flat, elongated clusters; the eigenvector of the smallest eigenvalue of a cluster’s covariance is the normal of a local line, so every cluster *is* a local linear model. Projecting the memberships onto $x$ gives the antecedent sets, and the clusters become rules of a Takagi–Sugeno model, which is compared with the model that `TSModel` identifies with `antecedent="gk"`.

![(a) fuzzy c-means: round clusters, (b) Gustafson–Kessel: flat clusters, local lines, (c) projections: the antecedent sets](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_05_clusters_to_rules_001.png)

```
FCM: 55 iterations; centers:
[[-2.28 -2.62]
 [-0.78 -1.49]
 [ 0.25  0.51]
 [ 2.07  2.51]]
IF x is about -2.19 (sigma 0.53) THEN y = 0.43 x + -1.64
IF x is about -0.56 (sigma 0.33) THEN y = 1.80 x + -0.12
IF x is about  0.49 (sigma 0.43) THEN y = 1.73 x +  0.12
IF x is about  2.20 (sigma 0.47) THEN y = 0.45 x +  1.60
clusters as rules          RMSE = 0.0681
TSModel(antecedent='gk')   RMSE = 0.0677

```

```Python
import matplotlib.pyplot as plt
import numpy as np
from fuzzyclust import GK
from matplotlib.patches import [Ellipse](https://matplotlib.org/stable/api/_as_gen/matplotlib.patches.Ellipse.html#matplotlib.patches.Ellipse)

from fuzzymbc import TSModel
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)

def f(x):
    return 2 * [np.tanh](https://numpy.org/doc/stable/reference/generated/numpy.tanh.html#numpy.tanh)(x) + 0.3 * x

rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(5)
x = rng.uniform(-3, 3, 300)
y = f(x) + 0.05 * rng.standard_normal(x.size)
Z = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([x, y])  # data in the product space
c, m = 4, 2.0

# [snippet:fcm]
# random fuzzy partition: every row sums to one
U = rng.dirichlet([np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(c), size=len(Z))
for it in range(100):
    W = U**m
    # cluster centers: weighted means of the data
    V = (W.T @ Z) / W.sum(axis=0)[:, None]
    # squared distances of every sample from every center
    D2 = ((Z[:, None, :] - V[None, :, :]) ** 2).sum(axis=2) + 1e-12
    # memberships: inverse relative distances
    R = D2 ** (-1 / (m - 1))
    U_new = R / R.sum(axis=1, keepdims=True)
    if [np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(np.abs(U_new - U)) < 1e-6:
        break
    U = U_new
print(f"FCM: {it} iterations; centers:")
print([np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(V[[np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(V[:, 0])], 2))
# [/snippet:fcm]

# [snippet:gk]
gk = GK(n_clusters=c, m=m, random_state=0, n_init=3).fit(Z)
order = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(gk.cluster_centers_[:, 0])
rules = 
for i in order:
    v, F = gk.cluster_centers_[i], gk.covariances_[i]
    # eigenvalues in ascending order: E[:, 0] is the normal
    lam, E = [np.linalg.eigh](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigh.html#numpy.linalg.eigh)(F)
    normal = E[:, 0]
    # local line through the center: y = slope * x + offset
    slope = -normal[0] / normal[1]
    offset = v[1] - slope * v[0]
    # Gaussian set from the projection of the cluster onto x
    u = gk.membership_[:, i] ** m
    sigma = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(u * (x - v[0]) ** 2) / [np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(u))
    rules.append((v[0], sigma, slope, offset))
    print(
        f"IF x is about {v[0]:5.2f} (sigma {sigma:.2f}) "
        f"THEN y = {slope:.2f} x + {offset:5.2f}"
    )
# [/snippet:gk]

# [snippet:ts]
def ts_from_clusters(xq):
    mu = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
        [[np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-0.5 * ((xq - cx) / s) ** 2) for cx, s, _, _ in rules]
    ).T
    beta = mu / mu.sum(axis=1, keepdims=True)  # normalized degrees
    local = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([a * xq + b for _, _, a, b in rules]).T
    return (beta * local).sum(axis=1)

pkg = TSModel(antecedent="gk", n_rules=c, estimation="local", random_state=0)
pkg.fit(x[:, None], y)
grid = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-3, 3, 301)
for name, yy in (
    ("clusters as rules", ts_from_clusters(grid)),
    ("TSModel(antecedent='gk')", pkg.predict(grid[:, None])),
):
    print(f"{name:26s} RMSE = {[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((yy - f(grid)) ** 2)):.4f}")
# [/snippet:ts]

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 3, figsize=(11.5, 3.5))
ax = axes[0]
ax.scatter(x, y, c=U.argmax(axis=1), cmap="tab10", s=5, vmin=0, vmax=9)
ax.plot(V[:, 0], V[:, 1], "k+", ms=10, mew=2)
ax.set_title("(a) fuzzy c-means: round clusters", fontsize=9)
ax = axes[1]
ax.scatter(x, y, color="#bbbbbb", s=4)
for j, i in enumerate(order):
    v, F = gk.cluster_centers_[i], gk.covariances_[i]
    lam, E = [np.linalg.eigh](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigh.html#numpy.linalg.eigh)(F)
    ang = [np.degrees](https://numpy.org/doc/stable/reference/generated/numpy.degrees.html#numpy.degrees)([np.arctan2](https://numpy.org/doc/stable/reference/generated/numpy.arctan2.html#numpy.arctan2)(E[1, 1], E[0, 1]))
    ax.add_patch(
        [Ellipse](https://matplotlib.org/stable/api/_as_gen/matplotlib.patches.Ellipse.html#matplotlib.patches.Ellipse)(
            v,
            4 * [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(lam[1]),
            4 * [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(lam[0]) + 0.05,
            angle=ang,
            fill=False,
            lw=1.5,
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
        )
    )
    cx, s, a, b = rules[j]
    seg = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(cx - 1.2, cx + 1.2, 5)
    ax.plot(seg, a * seg + b, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], lw=1.0, ls="--")
ax.set_xlim(-3.2, 3.2)
ax.set_ylim(-3.5, 3.5)
ax.set_title("(b) Gustafson–Kessel: flat clusters, local lines", fontsize=9)
ax = axes[2]
for j, (cx, s, _, _) in enumerate(rules):
    ax.plot(
        grid, [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-0.5 * ((grid - cx) / s) ** 2), color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j], lw=1.4
    )
ax.set_title("(c) projections: the antecedent sets", fontsize=9)
for a_ in axes:
    a_.set_xlabel("x")
axes[0].set_ylabel("y")
fig.tight_layout()

RESULTS = {
    "cl_rmse_rules": float(
        [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ts_from_clusters(grid) - f(grid)) ** 2))
    ),
    "cl_rmse_pkg": float(
        [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((pkg.predict(grid[:, None]) - f(grid)) ** 2))
    ),
    "cl_fcm_iter": int(it),
}
for j, (cx, s, a, b) in enumerate(rules):
    RESULTS[f"cl_center_{j}"] = float(cx)
    RESULTS[f"cl_slope_{j}"] = float(a)
    RESULTS[f"cl_tangent_{j}"] = float(2 / [np.cosh](https://numpy.org/doc/stable/reference/generated/numpy.cosh.html#numpy.cosh)(cx) ** 2 + 0.3)

```

**Total running time of the script:** (0 minutes 0.530 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
