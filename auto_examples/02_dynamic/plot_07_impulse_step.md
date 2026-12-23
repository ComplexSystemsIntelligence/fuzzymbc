> Two linear discrete-time models with unit static gain are compared: a first-order model y(k)=0.8,y(k-1)+0.2,u(k-1) and a second-order model with the poles 0.7 and 0.8, y(k)=1.5,y(k-1)-0.56,y(k-2)+0.06,u(k-1).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_07_impulse_step.html

# Impulse response, step response, gain and FIR models

Two linear discrete-time models with unit static gain are compared: a first-order model $y(k)=0.8\,y(k-1)+0.2\,u(k-1)$ and a second-order model with the poles 0.7 and 0.8, $y(k)=1.5\,y(k-1)-0.56\,y(k-2)+0.06\,u(k-1)$.

(a) The impulse response $h(k)$, the output after a unit pulse of the input. (b) The step response $S(k)=\sum_{l\le k}h(l)$, the output after a unit step; its final value is the static gain $K=\sum_k h(k)$. The time constant of the first-order model is the time at which the step response reaches 63 % of its final value. (c) A finite impulse response (FIR) model keeps only the first $N$ impulse-response coefficients, $\hat y(k)=\sum_{l=1}^{N}h(l)\,u(k-l)$; its step response stops rising after $N$ samples, so $N$ must cover the settling time of the process.

![(a) impulse response h(k), (b) step response S(k), (c) FIR models: truncated impulse response](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_07_impulse_step_001.png)

```
first order: poles [0.8], gain K = 1.000, sum of h = 0.999, S(n) = 0.999
second order: poles [0.8 0.7], gain K = 1.000, sum of h = 0.997, S(n) = 0.997

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import ARXModel
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)

# [snippet:responses]
first = ARXModel(
    A=[np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[[0.8]]]), B=[np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[[0.2]]]), c=[np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(1), nk=1
)
second = ARXModel(
    A=[np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[[1.5]], [[-0.56]]]),
    B=[np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[[0.06]]]),
    c=[np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(1),
    nk=1,
)
n = 30
for name, m in (("first order", first), ("second order", second)):
    S = [np.ravel](https://numpy.org/doc/stable/reference/generated/numpy.ravel.html#numpy.ravel)(m.step_response(n))  # S(1), ..., S(n)
    h = [np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)(
        [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0.0], S])
    )  # impulse response h(k) = S(k) - S(k-1)
    print(
        f"{name}: poles {[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(m.poles.real, 3)}, "
        f"gain K = {m.dcgain[0, 0]:.3f}, "
        f"sum of h = {h.sum():.3f}, S(n) = {S[-1]:.3f}"
    )
T63 = -1 / [np.log](https://numpy.org/doc/stable/reference/generated/numpy.log.html#numpy.log)(0.8)  # time constant of the first-order model, in samples
# FIR approximation of the second-order model with N coefficients
S2 = [np.ravel](https://numpy.org/doc/stable/reference/generated/numpy.ravel.html#numpy.ravel)(second.step_response(n))
h2 = [np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)([np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0.0], S2]))
fir = {
    N: [np.cumsum](https://numpy.org/doc/stable/reference/generated/numpy.cumsum.html#numpy.cumsum)([np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(1, n + 1) <= N, h2, 0.0))
    for N in (5, 10, 20)
}
# [/snippet:responses]

k = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(1, n + 1)
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 3, figsize=(11, 3.3))
for j, (name, m) in enumerate(
    (("first order", first), ("second order", second))
):
    S = [np.ravel](https://numpy.org/doc/stable/reference/generated/numpy.ravel.html#numpy.ravel)(m.step_response(n))
    h = [np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)([np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0.0], S]))
    axes[0].stem(
        k + 0.15 * j,
        h,
        linefmt=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
        markerfmt="o",
        basefmt=" ",
        label=name,
    )
    axes[1].plot(
        [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0], k]),
        [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0], S]),
        "o-",
        ms=3,
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j],
        label=name,
    )
axes[0].set_title("(a) impulse response h(k)", fontsize=9)
axes[0].set_xlabel("k")
axes[0].legend(fontsize=7)
axes[1].axhline(1.0, color="black", lw=0.8, ls="--")
axes[1].text(16, 1.03, "static gain K = 1", fontsize=8)
axes[1].axhline(0.632, color="#999999", lw=0.6, ls=":")
axes[1].axvline(T63, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0], lw=0.8, ls=":")
axes[1].text(
    T63 + 0.4,
    0.3,
    f"T = {T63:.1f} samples\n(63 %)",
    fontsize=7,
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[0],
)
axes[1].set_title("(b) step response S(k)", fontsize=9)
axes[1].set_xlabel("k")
axes[1].legend(fontsize=7, loc="lower right")
axes[2].plot(
    [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0], k]),
    [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0], S2]),
    color="black",
    lw=2.2,
    alpha=0.3,
    label="second-order model",
)
for j, (N, S) in enumerate(fir.items()):
    axes[2].plot(
        [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0], k]),
        [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0], S]),
        color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[j + 2],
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

```

**Total running time of the script:** (0 minutes 0.292 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
