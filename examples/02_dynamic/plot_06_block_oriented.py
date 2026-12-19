r"""
Hammerstein and Wiener systems: where the nonlinearity sits
===========================================================

Both systems consist of the same two blocks, a static nonlinearity
:math:`f(\cdot)` and a linear dynamic system :math:`G(q)`, in a different
order: the Hammerstein system distorts the *input* before the dynamics
(a valve characteristic), the Wiener system distorts the *output* after them
(a sensor or a titration curve).

The order is visible in the step responses. For a Hammerstein system the
nonlinearity only changes the size of the input step; the response is the
step response of :math:`G` scaled, so normalized responses of different
amplitudes coincide. For a Wiener system the nonlinearity bends the response
itself; its shape depends on the amplitude and direction of the step. Both
systems have the same steady-state characteristic :math:`y_s=f(u_s)` (the
linear part has unit gain).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.plotting import PALETTE


def f(v):
    return np.tanh(2.5 * (v - 0.5)) + 1.0  # saturating static nonlinearity


a = 0.85  # G(q) = (1 - a) q^-1 / (1 - a q^-1), unit gain


def linear(v, x0):
    x = np.empty_like(v)
    s = x0
    for k, vk in enumerate(v):
        x[k] = s
        s = a * s + (1 - a) * vk
    return x


# [snippet:blocks]
def hammerstein(u, u0):
    return linear(f(u), f(u0))  # u -> f -> G -> y


def wiener(u, u0):
    return f(linear(u, u0))  # u -> G -> f -> y


# [/snippet:blocks]


N, u0 = 40, 0.2
steps = [0.2, 0.5, 0.8]
fig, axes = plt.subplots(1, 3, figsize=(10, 3))
uu = np.linspace(0, 1, 200)
axes[0].plot(uu, f(uu), color="black", lw=1.4)
axes[0].plot([u0], [f(u0)], "o", color="black", ms=4)
for j, du in enumerate(steps):
    axes[0].plot([u0 + du], [f(u0 + du)], "o", color=PALETTE[j], ms=5)
axes[0].set_xlabel("$u_s$")
axes[0].set_ylabel("$y_s$")
axes[0].set_title("(a) steady-state characteristic", fontsize=9)
for col, (name, sysf) in enumerate(
    [("Hammerstein", hammerstein), ("Wiener", wiener)], start=1
):
    for j, du in enumerate(steps):
        u = np.full(N, u0 + du)
        y = sysf(u, u0)
        ax = axes[col]
        ax.plot(
            np.arange(N),
            (y - y[0]) / (y[-1] - y[0]),
            color=PALETTE[j],
            lw=1.4,
            label=f"Δu={du:g}",
        )
    axes[col].set_title(
        f"({'abc'[col]}) {name}: normalized step responses", fontsize=9
    )
    axes[col].set_xlabel("k")
    axes[col].legend(fontsize=7)
fig.tight_layout()

t50 = {}
for name, sysf in [("ham", hammerstein), ("wie", wiener)]:
    for du in (0.2, 0.8):
        y = sysf(np.full(N, u0 + du), u0)
        yn = (y - y[0]) / (y[-1] - y[0])
        t50[f"bo_t50_{name}_{int(10 * du)}"] = int(np.argmax(yn >= 0.5))
RESULTS = t50
print(RESULTS)
