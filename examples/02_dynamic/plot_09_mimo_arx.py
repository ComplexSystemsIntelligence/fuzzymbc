r"""
A two-input two-output ARX model: matrices, interactions and directions
=======================================================================

The simplified linear model of a high-purity distillation column in LV
configuration (Skogestad, 1997) has the steady-state gain matrix

.. math::
    \mathbf K=\begin{bmatrix}0.878&-0.864\\1.082&-1.096\end{bmatrix}

from reflux and boilup to the top and bottom compositions, and a common time
constant of 75 min. Sampled with :math:`T_s=1` min it becomes a first-order
MIMO ARX model :math:`\mathbf y(k)=\mathbf A_1\mathbf y(k-1)+\mathbf B_1\mathbf u(k-1)`
with diagonal :math:`\mathbf A_1=a\mathbf I` and :math:`\mathbf B_1=(1-a)\mathbf K`.
Every element :math:`b_{lj}` of :math:`\mathbf B_1` says how input :math:`j`
moves output :math:`l`; the off-diagonal elements are the interactions.

(a) The four step responses: each input moves both outputs. (b) The response
to moving both inputs together (low-gain direction) and in opposite directions
(high-gain direction): the gains differ by two orders of magnitude.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import ARXModel
from fuzzymbc.plotting import PALETTE

# [snippet:mimo]
K = np.array(
    [[0.878, -0.864], [1.082, -1.096]]
)  # steady-state gains: rows outputs, columns inputs
a = np.exp(-1.0 / 75.0)  # time constant 75 min, Ts = 1 min
column = ARXModel(
    A=np.array([a * np.eye(2)]),
    B=np.array([(1 - a) * K]),
    c=np.zeros(2),
    nk=1,
)
print(
    "A1 =\n", np.round(column.A[0], 4), "\nB1 =\n", np.round(column.B[0], 4)
)
print("static gain matrix:\n", np.round(column.dcgain, 3))
sv = np.linalg.svd(K, compute_uv=False)
print(
    f"singular values {np.round(sv, 3)}, condition number {sv[0] / sv[1]:.0f}"
)
S = column.step_response(
    400
)  # S[k, l, j]: output l after a unit step of input j
# [/snippet:mimo]

k = np.arange(1, 401)
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
names_u, names_y = ["reflux L", "boilup V"], ["top $y_D$", "bottom $x_B$"]
for j in range(2):
    for l in range(2):
        axes[0].plot(
            k,
            S[:, l, j],
            color=PALETTE[2 * j + l],
            lw=1.4,
            ls="-" if l == 0 else "--",
            label=f"{names_y[l]} after a step of {names_u[j]}",
        )
axes[0].set_xlabel("time [min]")
axes[0].set_title("(a) the four step responses", fontsize=9)
axes[0].legend(fontsize=6.5)
for d, (vec, name) in enumerate(
    [
        (np.array([1.0, 1.0]), "same direction: L = V = +1"),
        (np.array([1.0, -1.0]), "opposite: L = +1, V = -1"),
    ]
):
    resp = np.einsum("klj,j->kl", S, vec)
    axes[1].plot(
        k, resp[:, 0], color=PALETTE[d], lw=1.4, label=f"{name}: top"
    )
    axes[1].plot(
        k,
        resp[:, 1],
        color=PALETTE[d],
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
