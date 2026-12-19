r"""
Derivatives of grid-type fuzzy models (book Example 2.4)
========================================================

The gradient of a fuzzy model is needed for linearization, inversion and
model-based control. For a Ruspini partition the membership functions are
piecewise linear, so the derivative of a zero-order grid model is piecewise
constant — the closed form of the book (eq. 2.60), which coincides with
Cox's formula for B-splines. :meth:`~fuzzymbc.TSModel.jacobian` computes
the exact derivative (``"taylor"``) for any antecedent type; it is checked
here against finite differences, and compared with the derivative of the
LPV interpretation (``"lpv"``), which ignores the derivative of the
memberships.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel
from fuzzymbc.plotting import PALETTE

x = np.linspace(0, 2 * np.pi, 400)[:, None]
y = np.sin(x[:, 0])
# [snippet:jac]
zero = TSModel(n_sets=7, order=0).fit(x, y)
first = TSModel(n_sets=7, order=1, estimation="local").fit(x, y)
J0 = zero.jacobian(x, method="taylor")[:, 0, 0]
J1 = first.jacobian(x, method="taylor")[:, 0, 0]
J1_lpv = first.jacobian(x, method="lpv")[:, 0, 0]
h = 1e-6
fd = (first.predict(x + h) - first.predict(x - h)) / (2 * h)
cores = first.antecedent_.partitions[0].cores
smooth = (
    np.min(np.abs(x - cores[None, :]), axis=1) > 2 * h
)  # the derivative jumps at the cores
err = float(np.max(np.abs(J1 - fd)[smooth]))
print("max |Taylor - finite difference| away from the cores =", err)
# [/snippet:jac]

fig, axes = plt.subplots(2, 1, figsize=(8, 4.6), sharex=True)
axes[0].plot(x, y, color="black", lw=1.0, label=r"$\sin z$")
axes[0].plot(x, zero.predict(x), color=PALETTE[0], label="zero-order model")
axes[0].plot(
    x,
    first.predict(x),
    color=PALETTE[1],
    ls="--",
    label="first-order model (local LS)",
)
axes[0].legend(fontsize=8, frameon=False)
axes[0].set_ylabel("y")
axes[1].plot(x, np.cos(x[:, 0]), color="black", lw=1.0, label=r"$\cos z$")
axes[1].plot(x, J0, color=PALETTE[0], label="zero order, exact (eq. 2.60)")
axes[1].plot(x, J1, color=PALETTE[1], ls="--", label="first order, Taylor")
axes[1].plot(x, J1_lpv, color=PALETTE[2], ls=":", label="first order, LPV")
axes[1].legend(fontsize=8, frameon=False, ncol=2)
axes[1].set_ylabel("dy/dz")
axes[1].set_xlabel("z")
fig.tight_layout()

RESULTS = {"ex24_fd_err": err}
