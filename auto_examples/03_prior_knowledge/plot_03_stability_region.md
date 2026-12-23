> For y(k+1)=a_1y(k)+a_2y(k-1)+b_1u(k)+c the local model is stable if and only if (a_1,a_2) lies in the interior of the stability triangle a_2>-1, a_1+a_2<1, a_2-a_1<1 — linear inequalities, imposed with a small margin so that a…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_03_stability_region.html

# Stability of a second-order local model as linear constraints (book Example 4.4)

For $y(k+1)=a_1y(k)+a_2y(k-1)+b_1u(k)+c$ the local model is stable if and only if $(a_1,a_2)$ lies in the interior of the stability triangle $a_2>-1,\ a_1+a_2<1,\ a_2-a_1<1$ — linear inequalities, imposed with a small margin so that a root on the unit circle is excluded (`stable="exact"`). The MATLAB code of the book (`gener.m`) adds the coefficient conditions of a shifted polynomial (`stable="book"`): they cut out an inner part of the triangle, which still contains complex poles. For higher orders these legacy conditions are not sufficient; a fourth-order counterexample is checked at the end.

![plot 03 stability region](https://complexsystemsintelligence.github.io/fuzzymbc/_images/sphx_glr_plot_03_stability_region_001.png)

```
exact conditions == stability: True
book conditions imply stability: True
share of complex poles inside the book region: 0.6459627329192547
4th order: book conditions hold: True radius 1.298925987322656

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.identify import [stability_conditions](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.stability_conditions.html#fuzzymbc.identify.stability_conditions)
from fuzzymbc.plotting import [PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE), [PANNON_BLUE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PANNON_BLUE.html#fuzzymbc.plotting.PANNON_BLUE)

rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
a = rng.uniform(-2.2, 2.2, (6000, 2))
poles = [[np.roots](https://numpy.org/doc/stable/reference/generated/numpy.roots.html#numpy.roots)([1, -a1, -a2]) for a1, a2 in a]
stable = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[np.all](https://numpy.org/doc/stable/reference/generated/numpy.all.html#numpy.all)(np.abs(p) < 1) for p in poles])
# [snippet:regions]
G_exact, h_exact = [stability_conditions](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.stability_conditions.html#fuzzymbc.identify.stability_conditions)(2, "exact")
G_book, h_book = [stability_conditions](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.stability_conditions.html#fuzzymbc.identify.stability_conditions)(2, "book")
in_exact = [np.all](https://numpy.org/doc/stable/reference/generated/numpy.all.html#numpy.all)(a @ G_exact.T <= h_exact, axis=1)
in_book = [np.all](https://numpy.org/doc/stable/reference/generated/numpy.all.html#numpy.all)(a @ G_book.T <= h_book, axis=1)
# [/snippet:regions]
print("exact conditions == stability:", bool([np.all](https://numpy.org/doc/stable/reference/generated/numpy.all.html#numpy.all)(in_exact == stable)))
print("book conditions imply stability:", bool([np.all](https://numpy.org/doc/stable/reference/generated/numpy.all.html#numpy.all)(stable[in_book])))
complex_book = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[np.any](https://numpy.org/doc/stable/reference/generated/numpy.any.html#numpy.any)(np.abs(p.imag) > 1e-12) for p in poles])[
    in_book
]
print("share of complex poles inside the book region:", complex_book.mean())
# the legacy conditions do not guarantee stability for higher orders
a4 = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([2.0, -2.98, 1.98, -0.494])
G4, h4 = [stability_conditions](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.stability_conditions.html#fuzzymbc.identify.stability_conditions)(4, "book")
rho4 = [np.max](https://numpy.org/doc/stable/reference/generated/numpy.max.html#numpy.max)(np.abs([np.roots](https://numpy.org/doc/stable/reference/generated/numpy.roots.html#numpy.roots)([np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[1.0, -a4])))
print(
    "4th order: book conditions hold:",
    bool([np.all](https://numpy.org/doc/stable/reference/generated/numpy.all.html#numpy.all)(G4 @ a4 <= h4)),
    "radius",
    rho4,
)

fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(5.2, 4.4))
ax.plot(*a[stable & ~in_book].T, ".", ms=2, color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[5], label="stable")
ax.plot(
    *a[in_book].T,
    ".",
    ms=2,
    color=[PALETTE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE)[2],
    label="book conditions (legacy screening)",
)
ax.plot(*a[~stable].T, ".", ms=1, color="#cccccc", label="unstable")
tri = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[2, -1], [0, 1], [-2, -1], [2, -1]])
ax.plot(*tri.T, color=[PANNON_BLUE](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PANNON_BLUE.html#fuzzymbc.plotting.PANNON_BLUE), lw=1.5, label="stability triangle")
ax.set_xlabel("$a_1$")
ax.set_ylabel("$a_2$")
ax.legend(fontsize=7, frameon=False, loc="lower left", markerscale=4)
fig.tight_layout()
RESULTS = {
    "ex44_exact_ok": bool([np.all](https://numpy.org/doc/stable/reference/generated/numpy.all.html#numpy.all)(in_exact == stable)),
    "ex44_book_ok": bool([np.all](https://numpy.org/doc/stable/reference/generated/numpy.all.html#numpy.all)(stable[in_book])),
    "ex44_book_complex": f"{100 * complex_book.mean():.0f}",
    "ex44_a4_margin": f"{[np.min](https://numpy.org/doc/stable/reference/generated/numpy.min.html#numpy.min)(h4 - G4 @ a4):.3f}",
    "ex44_a4_rho": f"{rho4:.4f}",
}

```

**Total running time of the script:** (0 minutes 0.389 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
