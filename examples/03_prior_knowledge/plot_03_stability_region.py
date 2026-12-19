r"""
Stability of a second-order local model as linear constraints (book Example 4.4)
================================================================================

For :math:`y(k+1)=a_1y(k)+a_2y(k-1)+b_1u(k)+c` the local model is stable if
and only if :math:`(a_1,a_2)` lies in the stability triangle
:math:`a_2\ge-1,\ a_1+a_2\le1,\ a_2-a_1\le1` — linear inequalities, so
stability can be imposed on every rule of a TS model in a QP
(``stable="exact"``). The MATLAB code of the book (``gener.m``) adds the
coefficient conditions of the shifted polynomial, which restrict the local
models to non-oscillating, positive-real poles — a conservative choice for
overdamped processes (``stable="book"``). Random parameter pairs are
classified by their poles and by the two constraint sets.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.identify import stability_conditions
from fuzzymbc.plotting import PALETTE, PANNON_BLUE

rng = np.random.default_rng(0)
a = rng.uniform(-2.2, 2.2, (6000, 2))
poles = [np.roots([1, -a1, -a2]) for a1, a2 in a]
stable = np.array([np.all(np.abs(p) < 1) for p in poles])
# [snippet:regions]
G_exact, h_exact = stability_conditions(2, "exact")
G_book, h_book = stability_conditions(2, "book")
in_exact = np.all(a @ G_exact.T <= h_exact, axis=1)
in_book = np.all(a @ G_book.T <= h_book, axis=1)
# [/snippet:regions]
print("exact conditions == stability:", bool(np.all(in_exact == stable)))
print("book conditions imply stability:", bool(np.all(stable[in_book])))

fig, ax = plt.subplots(figsize=(5.2, 4.4))
ax.plot(*a[stable & ~in_book].T, ".", ms=2, color=PALETTE[5], label="stable")
ax.plot(
    *a[in_book].T,
    ".",
    ms=2,
    color=PALETTE[2],
    label="book conditions (stable, real positive poles)",
)
ax.plot(*a[~stable].T, ".", ms=1, color="#cccccc", label="unstable")
tri = np.array([[2, -1], [0, 1], [-2, -1], [2, -1]])
ax.plot(*tri.T, color=PANNON_BLUE, lw=1.5, label="stability triangle")
ax.set_xlabel("$a_1$")
ax.set_ylabel("$a_2$")
ax.legend(fontsize=7, frameon=False, loc="lower left", markerscale=4)
fig.tight_layout()
RESULTS = {
    "ex44_exact_ok": bool(np.all(in_exact == stable)),
    "ex44_book_ok": bool(np.all(stable[in_book])),
}
