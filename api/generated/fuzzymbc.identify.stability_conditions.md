> Linear stability conditions Galeh for an AR polynomial. For A(z)=z^n_a-a_1z^n_a-1-…-a_n_a two sets of linear conditions are available: kind="exact" (n_a≤2 only): the strict Schur region, the open interval |a_1|<1 or the interior…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.stability_conditions.html

# fuzzymbc.identify.stability_conditions

fuzzymbc.identify.stability_conditions(*na*, *kind='book'*, *margin=1e-06*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/constraints.html#stability_conditions)

Linear stability conditions $\mathbf{G}\mathbf{a}\le\mathbf{h}$ for an AR polynomial.

For $A(z)=z^{n_a}-a_1z^{n_a-1}-\dots-a_{n_a}$ two sets of linear conditions are available:

- `kind="exact"` ($n_a\le2$ only): the strict Schur region, the open interval $|a_1|<1$ or the interior of the stability triangle $a_2>-1,\ a_1+a_2<1,\ a_2-a_1<1$. The strict inequalities are imposed with the safety `margin` (the closed region would admit a root on the unit circle, e.g. $a_1=1$, whose static gain is undefined).

- `kind="book"`: the legacy conditions of the 2003 book (`gener.m`). The bilinear map $z=(1+w)/(1-w)$ gives coefficients that are linear in $\mathbf{a}$; their positivity is combined with the positivity of the coefficients of $A(1-s)$. For $n_a=1$ the region is $0\le a_1\le1$; for $n_a=2$ it is an inner part of the stability triangle that still admits complex poles (e.g. $\mathbf a=(0.3,-0.1)$, poles $0.15\pm0.278i$); for $n_a\ge3$ the conditions are *not* sufficient: the fourth-order polynomial with $\mathbf a=(2,-2.98,1.98,-0.494)$ satisfies them with poles outside the unit circle. Use them as a screening step and check the roots of every fitted polynomial ([`fuzzymbc.analysis.rule_poles()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.rule_poles.html#fuzzymbc.analysis.rule_poles)).

Returns:

**G**(`m`, `na`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), `h`(m,) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

## Examples using `fuzzymbc.identify.stability_conditions`

!

[Stability of a second-order local model as linear constraints (book Example 4.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_03_stability_region.html)

Stability of a second-order local model as linear constraints (book Example 4.4)
