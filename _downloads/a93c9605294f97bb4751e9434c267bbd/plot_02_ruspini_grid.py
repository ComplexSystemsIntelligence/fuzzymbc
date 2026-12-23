r"""
Ruspini partition of a two-dimensional input space (book Example 2.2)
=====================================================================

A grid of :math:`3\times3` triangular sets that sum to one (a Ruspini
partition) is placed over the data range of two inputs, and the consequents
of the nine rules are estimated by least squares for the toy function
:math:`y=z_1^2+z_2`. With triangular sets and first-order consequents the
model is piecewise quadratic, so it reproduces the function exactly when the
consequents are estimated *globally*. The local models of such an exact
global fit are, however, not the tangent planes of the function, which is
the subject of Chapter 3 (local versus global interpretation).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.plotting import PALETTE, plot_surface

# [snippet:fit]
rng = np.random.default_rng(0)
Z = rng.random((100, 2))
y = Z[:, 0] ** 2 + Z[:, 1]
model = TSModel(
    n_sets=[3, 3], estimation="global", feature_names=["z1", "z2"]
).fit(Z, y)
mse = float(np.mean((model.predict(Z) - y) ** 2))
print(f"MSE = {mse:.2e}, rules = {model.n_rules_}")
# [/snippet:fit]

fig = plt.figure(figsize=(9, 3.8))
ax = fig.add_subplot(1, 2, 1, projection="3d")
g1, g2 = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 30))
B = model.firing_strengths(np.column_stack([g1.ravel(), g2.ravel()]))
for i in range(model.n_rules_):
    ax.plot_wireframe(
        g1,
        g2,
        B[:, i].reshape(g1.shape),
        color=PALETTE[i % 8],
        lw=0.4,
        rstride=2,
        cstride=2,
    )
ax.set_xlabel("$z_1$")
ax.set_ylabel("$z_2$")
ax.set_zlabel(r"$\bar\beta_i$")
ax.set_title("(a) normalized firing strengths")
ax2 = fig.add_subplot(1, 2, 2, projection="3d")
plot_surface(
    model.predict,
    (0, 1),
    (0, 1),
    ax=ax2,
    data=np.column_stack([Z, y]),
    xlabel="$z_1$",
    ylabel="$z_2$",
    zlabel="$y$",
)
ax2.set_title("(b) model output and data")
fig.tight_layout()

RESULTS = {"ex22_mse": mse}
