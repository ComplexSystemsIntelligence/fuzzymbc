> The simplified linear model of a high-purity distillation column in LV configuration (Skogestad, 1997) has the steady-state gain matrix from reflux and boilup to the top and bottom compositions, and a common time constant of 75…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_09_mimo_arx.html

# A two-input two-output ARX model: matrices, interactions and directions

The simplified linear model of a high-purity distillation column in LV configuration (Skogestad, 1997) has the steady-state gain matrix

$$
\begin{split}\mathbf K=\begin{bmatrix}0.878&-0.864\\1.082&-1.096\end{bmatrix}\end{split}
$$

from reflux and boilup to the top and bottom compositions, and a common time constant of 75 min. Sampled with $T_s=1$ min it becomes a first-order MIMO ARX model $\mathbf y(k)=\mathbf A_1\mathbf y(k-1)+\mathbf B_1\mathbf u(k-1)$ with diagonal $\mathbf A_1=a\mathbf I$ and $\mathbf B_1=(1-a)\mathbf K$. Every element $b_{lj}$ of $\mathbf B_1$ says how input $j$ moves output $l$; the off-diagonal elements are the interactions.

(a) The four step responses: each input moves both outputs. (b) The response to moving both inputs together (low-gain direction) and in opposite directions (high-gain direction): the gains differ by two orders of magnitude.

![(a) the four step responses, (b) low-gain and high-gain directions](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_09_mimo_arx_001.png)

```
A1 =
 [[0.9868 0.    ]
 [0.     0.9868]]
B1 =
 [[ 0.0116 -0.0114]
 [ 0.0143 -0.0145]]
static gain matrix:
 [[ 0.878 -0.864]
 [ 1.082 -1.096]]
singular values [1.972 0.014], condition number 142

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import ARXModel
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)

# [snippet:mimo]
K = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [[0.878, -0.864], [1.082, -1.096]]
)  # steady-state gains: rows outputs, columns inputs
a = [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-1.0 / 75.0)  # time constant 75 min, Ts = 1 min
column = ARXModel(
    A=[np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([a * [np.eye](https://numpy.org/doc/stable/reference/generated/numpy.eye.html#numpy.eye)(2)]),
    B=[np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([(1 - a) * K]),
    c=[np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(2),
    nk=1,
)
print(
    "A1 =\n", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(column.A[0], 4), "\nB1 =\n", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(column.B[0], 4)
)
print("static gain matrix:\n", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(column.dcgain, 3))
sv = [np.linalg.svd](https://numpy.org/doc/stable/reference/generated/numpy.linalg.svd.html#numpy.linalg.svd)(K, compute_uv=False)
print(
    f"singular values {[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(sv, 3)}, condition number {sv[0] / sv[1]:.0f}"
)
S = column.step_response(
    400
)  # S[k, l, j]: output l after a unit step of input j
# [/snippet:mimo]

k = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(1, 401)
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(10, 3.4))
names_u, names_y = ["reflux L", "boilup V"], ["top $y_D$", "bottom $x_B$"]
for j in range(2):
    for l in range(2):
        axes[0].plot(
            k,
            S[:, l, j],
            color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[2 * j + l],
            lw=1.4,
            ls="-" if l == 0 else "--",
            label=f"{names_y[l]} after a step of {names_u[j]}",
        )
axes[0].set_xlabel("time [min]")
axes[0].set_title("(a) the four step responses", fontsize=9)
axes[0].legend(fontsize=6.5)
for d, (vec, name) in enumerate(
    [
        ([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.0, 1.0]), "same direction: L = V = +1"),
        ([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.0, -1.0]), "opposite: L = +1, V = -1"),
    ]
):
    resp = [np.einsum](https://numpy.org/doc/stable/reference/generated/numpy.einsum.html#numpy.einsum)("klj,j->kl", S, vec)
    axes[1].plot(
        k, resp[:, 0], color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[d], lw=1.4, label=f"{name}: top"
    )
    axes[1].plot(
        k,
        resp[:, 1],
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[d],
        lw=1.4,
        ls="--",
        label=f"{name}: bottom",
    )
axes[1].set_xlabel("time [min]")
axes[1].set_title("(b) low-gain and high-gain directions", fontsize=9)
axes[1].legend(fontsize=6.5)
fig.tight_layout()

RESULTS = {
    "mimo_a": float(a),
    "mimo_sv1": float(sv[0]),
    "mimo_sv2": float(sv[1]),
    "mimo_cond": float(sv[0] / sv[1]),
}

```

**Total running time of the script:** (0 minutes 0.250 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
