r"""
A two-dimensional (multivariate) membership function (book Example 2.3)
=======================================================================

Five nodes, the corners of the unit square and its center, are triangulated
by Delaunay's algorithm. The multivariate membership function of the center
node is the pyramid that is one at the center and zero at all other nodes;
inside every triangle the memberships are the barycentric coordinates of the
point. For :math:`\mathbf z=[0.1,\ 0.2]` the memberships of the three
vertices of the containing triangle are computed explicitly.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import MMFModel
from fuzzymbc.plotting import PALETTE, PANNON_BLUE

# [snippet:mmf]
nodes = np.array([[0, 0], [1, 0], [0, 1], [1, 1], [0.5, 0.5]], float)
mmf = MMFModel(n_nodes=5, nodes=nodes).fit(
    nodes, np.zeros(5)
)  # geometry only
z = np.array([[0.1, 0.2]])
mu = mmf.memberships(z)[0]
print("memberships of the nodes:", np.round(mu, 3), "sum =", mu.sum())
# [/snippet:mmf]

fig = plt.figure(figsize=(9, 3.8))
ax = fig.add_subplot(1, 2, 1, projection="3d")
ax.plot_trisurf(
    mmf.nodes_[:, 0],
    mmf.nodes_[:, 1],
    (np.arange(5) == 4).astype(float),
    triangles=mmf.simplices_,
    color=PALETTE[5],
    edgecolor=PANNON_BLUE,
    lw=0.6,
    alpha=0.8,
)
ax.set_xlabel("$z_1$")
ax.set_ylabel("$z_2$")
ax.set_zlabel(r"$\mu_5$")
ax.set_title("(a) membership function of the center node")
ax2 = fig.add_subplot(1, 2, 2)
ax2.triplot(
    mmf.nodes_[:, 0], mmf.nodes_[:, 1], mmf.simplices_, color=PANNON_BLUE
)
ax2.plot(*z.T, "o", color=PALETTE[1])
for v, (x, yv) in enumerate(mmf.nodes_):
    ax2.annotate(
        f"$n_{v + 1}$  ({mu[v]:.2f})",
        (x, yv),
        textcoords="offset points",
        xytext=(4, 4),
        fontsize=8,
    )
ax2.set_xlabel("$z_1$")
ax2.set_ylabel("$z_2$")
ax2.set_title("(b) Delaunay partition and memberships of $z$")
ax2.set_aspect("equal")
fig.tight_layout()

RESULTS = {"ex23_mu": mu.round(4).tolist()}
