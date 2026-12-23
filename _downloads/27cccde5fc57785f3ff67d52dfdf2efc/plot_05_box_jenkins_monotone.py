r"""
Monotonicity constraints on a grid-type model: Box–Jenkins furnace (book Example 4.8)
=====================================================================================

The gas furnace data of Box and Jenkins (measured, 296 samples) are modeled
by a zero-order grid model :math:`y(k+1)=f(u(k-2),y(k))` with 4 × 4 rules.
Physical knowledge says that the CO\ :sub:`2` concentration increases with
its previous value and decreases with the methane feed (the output is the
CO\ :sub:`2` content of the outlet gas). Unconstrained least squares fits
the data, but rules that receive few data get arbitrary consequents and the
surface is not monotonic. With :func:`~fuzzymbc.grid_monotonicity` the
consequents of neighboring rules are forced to increase by at least 0.25 in
the :math:`y(k)` direction and to decrease in the :math:`u(k-2)` direction.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel, grid_monotonicity
from fuzzymbc.datasets import load_box_jenkins
from fuzzymbc.identify import bounds_constraints
from fuzzymbc.plotting import plot_surface, tag_data_source

bj = load_box_jenkins()
nd = 3
X = np.column_stack([bj.u[: 296 - nd], bj.y[nd - 1 : 295]])  # [u(k-2), y(k)]
y = bj.y[nd:296]  # y(k+1)
# [snippet:monotone]
free = TSModel(
    n_sets=[4, 4],
    order=0,
    estimation="global",
    feature_names=["u(k-2)", "y(k)"],
).fit(X, y)
mono = grid_monotonicity(
    [4, 4], min_step=[0.25, 0.25], increasing=[False, True]
) + bounds_constraints(16, y.min(), y.max())
constrained = TSModel(
    n_sets=[4, 4],
    order=0,
    estimation="global",
    constraints=mono,
    feature_names=["u(k-2)", "y(k)"],
).fit(X, y)
# [/snippet:monotone]
mse = {
    name: float(np.mean((m.predict(X) - y) ** 2))
    for name, m in [("free", free), ("monotone", constrained)]
}
print("one-step MSE:", mse)
print(
    "monotonicity violated by the free model:",
    mono.violation(free.consequent_vector()) > 1e-9,
)

fig = plt.figure(figsize=(9, 3.8))
for j, (name, m) in enumerate(
    [("unconstrained", free), ("monotone (prior knowledge)", constrained)]
):
    ax = fig.add_subplot(1, 2, j + 1, projection="3d")
    plot_surface(
        m.predict,
        (X[:, 0].min(), X[:, 0].max()),
        (X[:, 1].min(), X[:, 1].max()),
        ax=ax,
        data=np.column_stack([X, y]),
        xlabel="u(k-2)",
        ylabel="y(k)",
        zlabel="y(k+1)",
    )
    ax.set_title(
        f"({'ab'[j]}) {name}, MSE {mse['free' if j == 0 else 'monotone']:.3f}",
        fontsize=9,
    )
    tag_data_source(ax, measured=True)
fig.tight_layout()
RESULTS = {"ex48_mse_free": mse["free"], "ex48_mse_mono": mse["monotone"]}
