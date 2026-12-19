r"""
Multivariate membership functions: barycentric coordinates by hand
===================================================================

Five nodes on the unit square (the four corners and an inner node) are
triangulated. A point inside a triangle is a unique convex combination of the
triangle's vertices; the weights, its barycentric coordinates, are the
memberships of the point in the rules attached to the vertices. They are
computed by hand from a 3 × 3 linear system and compared with
:class:`~fuzzymbc.MMFModel`. The model fitted to :math:`y=x_1^2+x_2` is
piecewise affine: inside each triangle it is an exact local linear model.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.tri import Triangulation

from fuzzymbc import MMFModel
from fuzzymbc.plotting import PALETTE

rng = np.random.default_rng(2)
X = np.vstack([rng.uniform(0, 1, (400, 2)), [[0, 0], [1, 0], [0, 1], [1, 1]]])
y = X[:, 0] ** 2 + X[:, 1]

# [snippet:bary]
model = MMFModel(n_nodes=5, nodes=[[0.6, 0.4]]).fit(X, y)
x = np.array([0.5, 0.2])
s = model.find_simplex(x[None, :])[0]
# the three vertices of the triangle that contains x
V = model.nodes_[model.simplices_[s]]
# solve sum_l mu_l n_l = x and sum_l mu_l = 1
A = np.vstack([V.T, np.ones(3)])
mu = np.linalg.solve(A, np.append(x, 1.0))
mu_pkg = model.memberships(x[None, :])[0, model.simplices_[s]]
print("vertices:", np.round(V, 2).tolist())
print("by hand:", np.round(mu, 4), " MMFModel:", np.round(mu_pkg, 4))
# [/snippet:bary]

# [snippet:local]
# local model of the triangle: y = g1 x1 + g2 x2 + h
g1, g2, h = model.local_parameters()[s]
y_model = model.predict(x[None, :])[0]
y_local = g1 * x[0] + g2 * x[1] + h
y_nodes = mu @ model.values_[model.simplices_[s]]
print(f"y = {g1:.3f} x1 + {g2:.3f} x2 + {h:.3f}")
print(f"model {y_model:.4f}, local {y_local:.4f}, nodes {y_nodes:.4f}")
# [/snippet:local]

fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
ax = axes[0]
tri = Triangulation(model.nodes_[:, 0], model.nodes_[:, 1], model.simplices_)
ax.triplot(tri, color=PALETTE[0], lw=1.2)
ax.fill(*V[[0, 1, 2, 0]].T, color=PALETTE[1], alpha=0.15)
for j, (vx, vy) in enumerate(V):
    ax.plot([x[0], vx], [x[1], vy], ":", color="gray", lw=0.8)
    ax.annotate(
        f"μ = {mu[j]:.2f}",
        (vx, vy),
        textcoords="offset points",
        xytext=(6, 6 if vy < 0.5 else -12),
        fontsize=8,
    )
ax.plot(*x, "o", color=PALETTE[1])
ax.plot(model.nodes_[:, 0], model.nodes_[:, 1], "o", color=PALETTE[0], ms=5)
ax.set_xlabel("$x_1$")
ax.set_ylabel("$x_2$")
ax.set_aspect("equal")
ax.set_title(
    "(a) Delaunay partition and the memberships of a point", fontsize=9
)
ax = fig.add_subplot(1, 2, 2, projection="3d")
axes[1].remove()
ax.plot_trisurf(
    tri, model.values_, color=PALETTE[0], alpha=0.35, edgecolor=PALETTE[0]
)
gx, gy = np.meshgrid(np.linspace(0, 1, 20), np.linspace(0, 1, 20))
ax.plot_wireframe(gx, gy, gx**2 + gy, color="gray", lw=0.4)
ax.set_xlabel("$x_1$")
ax.set_ylabel("$x_2$")
ax.set_title("(b) piecewise affine model and $y=x_1^2+x_2$", fontsize=9)
fig.tight_layout()

RESULTS = {f"bary_mu_{j}": float(mu[j]) for j in range(3)}
RESULTS.update(
    {
        "bary_g1": float(g1),
        "bary_g2": float(g2),
        "bary_h": float(h),
        "bary_y": float(model.predict(x[None, :])[0]),
    }
)
