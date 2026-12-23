r"""
Crisp and fuzzy rules of a SISO Takagi–Sugeno model (book Example 2.1)
======================================================================

Three rules with first-order consequents,

.. math::
    R_1:\ \text{if } z \text{ is small then } y=0.1z+6.4,\quad
    R_2:\ \text{if } z \text{ is medium then } y=-0.5z+4,\quad
    R_3:\ \text{if } z \text{ is large then } y=z-2,

are evaluated with crisp (rectangular) and with fuzzy (triangular,
overlapping) antecedent sets. Crisp rules give a discontinuous piecewise
linear map; overlapping sets interpolate the local models into a smooth
nonlinear function. The rule base is written by hand, so the model is built
with :meth:`~fuzzymbc.TSModel.from_rules` without data.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import Partition, RuleAntecedent, TSModel
from fuzzymbc.plotting import PALETTE, plot_memberships

# [snippet:rules]
theta = np.array([[0.1, 6.4], [-0.5, 4.0], [1.0, -2.0]])  # [a_i, b_i]
labels = ["small", "medium", "large"]
crisp = Partition.trapezoids(
    [(-10, -10, -4, -4), (-4, -4, 4, 4), (4, 4, 10, 10)],
    name="z",
    labels=labels,
)
fuzzy = Partition.trapezoids(
    [(-20, -10, -10, 0), (-10, 0, 0, 10), (0, 10, 10, 20)],
    name="z",
    labels=labels,
)
models = {
    name: TSModel.from_rules(RuleAntecedent([p]), theta, feature_names=["z"])
    for name, p in [("crisp", crisp), ("fuzzy", fuzzy)]
}
z = np.linspace(-10, 10, 401)[:, None]
# [/snippet:rules]

fig, axes = plt.subplots(2, 2, figsize=(9, 5.2), sharex=True)
for row, (name, part) in enumerate([("crisp", crisp), ("fuzzy", fuzzy)]):
    plot_memberships(
        part,
        z[:, 0],
        ax=axes[row, 0],
        title=f"({'ac'[row]}) antecedents, {name} rules",
    )
    m = models[name]
    for i in range(3):
        axes[row, 1].plot(
            z,
            theta[i, 0] * z[:, 0] + theta[i, 1],
            color=PALETTE[i],
            lw=0.8,
            ls=":",
        )
    axes[row, 1].plot(z, m.predict(z), color="black", lw=1.6)
    axes[row, 1].set_ylim(0, 8)
    axes[row, 1].set_ylabel("y")
    axes[row, 1].set_title(f"({'bd'[row]}) input–output map, {name} rules")
axes[1, 0].set_xlabel("z")
axes[1, 1].set_xlabel("z")
fig.tight_layout()

RESULTS = {"ex21_y0_fuzzy": float(models["fuzzy"].predict([[0.0]])[0])}
print(models["fuzzy"].describe())
