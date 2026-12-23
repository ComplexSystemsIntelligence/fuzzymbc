r"""
From an ARX model to state-space form
=====================================

The second-order ARX model

.. math::
    y(k)=1.5\,y(k-1)-0.56\,y(k-2)+0.06\,u(k-1)+0.04\,u(k-2)

is written in state-space form with the *measured* state
:math:`\mathbf x(k)=[\,y(k),\ y(k-1),\ u(k-1)\,]^\mathsf{T}`: the past values
the model needs to compute the next output. The matrices follow from the ARX
coefficients by shifting the delay chains. Simulating both forms with the same
input gives the same output, and the eigenvalues of the state matrix contain
the poles of the model.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import ARXModel
from fuzzymbc.plotting import PALETTE

# [snippet:ss]
arx = ARXModel(
    A=np.array([[[1.5]], [[-0.56]]]),
    B=np.array([[[0.06]], [[0.04]]]),
    c=np.zeros(1),
    nk=1,
)
F, G, H, f = arx.to_ss()  # x(k+1) = F x(k) + G u(k) + f,  y(k) = H x(k)
print("F =\n", F, "\nG =", G.ravel(), "\nH =", H.ravel())
print(
    "eigenvalues of F:",
    np.round(np.linalg.eigvals(F), 3),
    " poles of the ARX model:",
    np.round(arx.poles, 3),
)
u = np.repeat([0.0, 1.0, 0.5, 1.5], 15)
y_arx = np.ravel(arx.simulate(u[:, None]))
x = np.zeros(F.shape[0])
y_ss = []
for uk in u:  # the state-space recursion
    y_ss.append((H @ x).item())
    x = F @ x + G @ np.atleast_1d(uk) + f
print(
    "largest difference between the two simulations:",
    np.max(np.abs(np.array(y_ss) - y_arx)),
)
# [/snippet:ss]

fig, ax = plt.subplots(figsize=(6.4, 2.8))
ax.step(
    np.arange(u.size),
    u,
    where="post",
    color="#999999",
    lw=1.0,
    label="input u",
)
ax.plot(
    np.arange(u.size),
    y_arx,
    "o",
    ms=4,
    color=PALETTE[0],
    mfc="white",
    label="ARX recursion",
)
ax.plot(
    np.arange(u.size),
    y_ss,
    "-",
    color=PALETTE[1],
    lw=1.2,
    label="state-space recursion",
)
ax.set_xlabel("k")
ax.legend(fontsize=7)
fig.tight_layout()

RESULTS = {"ss_maxdiff": float(np.max(np.abs(np.array(y_ss) - y_arx)))}
