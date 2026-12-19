r"""
Impulse response, step response, gain and FIR models
====================================================

Two linear discrete-time models with unit static gain are compared: a
first-order model :math:`y(k)=0.8\,y(k-1)+0.2\,u(k-1)` and a second-order
model with the poles 0.7 and 0.8, :math:`y(k)=1.5\,y(k-1)-0.56\,y(k-2)+0.06\,u(k-1)`.

(a) The impulse response :math:`h(k)`, the output after a unit pulse of the
input. (b) The step response :math:`S(k)=\sum_{l\le k}h(l)`, the output after
a unit step; its final value is the static gain :math:`K=\sum_k h(k)`. The
time constant of the first-order model is the time at which the step response
reaches 63 % of its final value. (c) A finite impulse response (FIR) model
keeps only the first :math:`N` impulse-response coefficients,
:math:`\hat y(k)=\sum_{l=1}^{N}h(l)\,u(k-l)`; its step response stops rising after
:math:`N` samples, so :math:`N` must cover the settling time of the process.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import ARXModel
from fuzzymbc.plotting import PALETTE

# [snippet:responses]
first = ARXModel(
    A=np.array([[[0.8]]]), B=np.array([[[0.2]]]), c=np.zeros(1), nk=1
)
second = ARXModel(
    A=np.array([[[1.5]], [[-0.56]]]),
    B=np.array([[[0.06]]]),
    c=np.zeros(1),
    nk=1,
)
n = 30
for name, m in (("first order", first), ("second order", second)):
    S = np.ravel(m.step_response(n))  # S(1), ..., S(n)
    h = np.diff(
        np.concatenate([[0.0], S])
    )  # impulse response h(k) = S(k) - S(k-1)
    print(
        f"{name}: poles {np.round(m.poles.real, 3)}, "
        f"gain K = {m.dcgain[0, 0]:.3f}, "
        f"sum of h = {h.sum():.3f}, S(n) = {S[-1]:.3f}"
    )
T63 = -1 / np.log(0.8)  # time constant of the first-order model, in samples
# FIR approximation of the second-order model with N coefficients
S2 = np.ravel(second.step_response(n))
h2 = np.diff(np.concatenate([[0.0], S2]))
fir = {
    N: np.cumsum(np.where(np.arange(1, n + 1) <= N, h2, 0.0))
    for N in (5, 10, 20)
}
# [/snippet:responses]

k = np.arange(1, n + 1)
fig, axes = plt.subplots(1, 3, figsize=(11, 3.3))
for j, (name, m) in enumerate(
    (("first order", first), ("second order", second))
):
    S = np.ravel(m.step_response(n))
    h = np.diff(np.concatenate([[0.0], S]))
    axes[0].stem(
        k + 0.15 * j,
        h,
        linefmt=PALETTE[j],
        markerfmt="o",
        basefmt=" ",
        label=name,
    )
    axes[1].plot(
        np.concatenate([[0], k]),
        np.concatenate([[0], S]),
        "o-",
        ms=3,
        color=PALETTE[j],
        label=name,
    )
axes[0].set_title("(a) impulse response h(k)", fontsize=9)
axes[0].set_xlabel("k")
axes[0].legend(fontsize=7)
axes[1].axhline(1.0, color="black", lw=0.8, ls="--")
axes[1].text(16, 1.03, "static gain K = 1", fontsize=8)
axes[1].axhline(0.632, color="#999999", lw=0.6, ls=":")
axes[1].axvline(T63, color=PALETTE[0], lw=0.8, ls=":")
axes[1].text(
    T63 + 0.4,
    0.3,
    f"T = {T63:.1f} samples\n(63 %)",
    fontsize=7,
    color=PALETTE[0],
)
axes[1].set_title("(b) step response S(k)", fontsize=9)
axes[1].set_xlabel("k")
axes[1].legend(fontsize=7, loc="lower right")
axes[2].plot(
    np.concatenate([[0], k]),
    np.concatenate([[0], S2]),
    color="black",
    lw=2.2,
    alpha=0.3,
    label="second-order model",
)
for j, (N, S) in enumerate(fir.items()):
    axes[2].plot(
        np.concatenate([[0], k]),
        np.concatenate([[0], S]),
        color=PALETTE[j + 2],
        lw=1.3,
        label=f"FIR, N = {N}",
    )
axes[2].set_title("(c) FIR models: truncated impulse response", fontsize=9)
axes[2].set_xlabel("k")
axes[2].legend(fontsize=7, loc="lower right")
fig.tight_layout()

RESULTS = {
    "ir_T63": float(T63),
    "ir_fir5": float(fir[5][-1]),
    "ir_fir10": float(fir[10][-1]),
    "ir_fir20": float(fir[20][-1]),
}
