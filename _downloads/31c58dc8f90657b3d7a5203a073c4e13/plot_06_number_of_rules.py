r"""
How many rules? Cluster validity and model error
================================================

The number of clusters is the number of rules. Two kinds of evidence are
compared for the data of :math:`y=2\tanh x+0.3x`: cluster validity indices,
which judge the partition itself (the partition coefficient PC grows when the
clusters are well separated, the Xie–Beni index XB falls when they are compact
and far apart), and the error of the resulting Takagi–Sugeno model on
validation data. Validity indices measure how well the data are *grouped*,
the model error how well the rules *explain* the output; they need not agree.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from fuzzyclust import GK
from fuzzyclust.validity import scan_n_clusters

from fuzzymbc import TSModel
from fuzzymbc.plotting import PALETTE


def f(x):
    return 2 * np.tanh(x) + 0.3 * x


rng = np.random.default_rng(5)
x = rng.uniform(-3, 3, 300)
y = f(x) + 0.05 * rng.standard_normal(x.size)
x_val = rng.uniform(-3, 3, 300)
y_val = f(x_val) + 0.05 * rng.standard_normal(x_val.size)

# [snippet:validity]
counts = range(2, 9)
table = scan_n_clusters(
    GK(random_state=0, n_init=3),
    np.column_stack([x, y]),
    counts,
    indices=["PC", "XB"],
)
table["model RMSE"] = [
    np.sqrt(
        np.mean(
            (
                TSModel(antecedent="gk", n_rules=c, random_state=0)
                .fit(x[:, None], y)
                .predict(x_val[:, None])
                - y_val
            )
            ** 2
        )
    )
    for c in counts
]
print(table.round(4))
# [/snippet:validity]

fig, axes = plt.subplots(1, 3, figsize=(11, 3.0))
for j, col in enumerate(["PC", "XB", "model RMSE"]):
    axes[j].plot(
        list(counts), table[col].values, "o-", color=PALETTE[j], lw=1.2
    )
    axes[j].set_xlabel("number of clusters (rules)")
    axes[j].set_title(f"({'abc'[j]}) {col}", fontsize=9)
axes[2].axhline(0.05, color="black", lw=0.8, ls=":")
axes[2].text(8, 0.052, "noise level", ha="right", fontsize=7)
fig.tight_layout()

RESULTS = {
    f"nr_rmse_{c}": float(v)
    for c, v in zip(counts, table["model RMSE"].values)
}
RESULTS.update(
    {f"nr_pc_{c}": float(v) for c, v in zip(counts, table["PC"].values)}
)
RESULTS.update(
    {f"nr_xb_{c}": float(v) for c, v in zip(counts, table["XB"].values)}
)
