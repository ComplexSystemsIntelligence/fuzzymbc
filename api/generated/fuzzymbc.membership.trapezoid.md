> Trapezoidal membership function trap(x;a,b,c,d). a == b gives a left shoulder that is one for x >= a up to c, c == d a right shoulder; the MATLAB function ftrapezoid of the book follows the same convention.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.trapezoid.html

# fuzzymbc.membership.trapezoid

fuzzymbc.membership.trapezoid(*x*, *a*, *b*, *c*, *d*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#trapezoid)

Trapezoidal membership function $\mathrm{trap}(x;a,b,c,d)$.

`a==b` gives a left shoulder that is one for `x>=a` up to `c`, `c==d` a right shoulder; the MATLAB function `ftrapezoid` of the book follows the same convention.

Examples

```
>>> trapezoid([0.0, 0.5, 1.0, 2.0, 3.5], 0, 1, 2, 4).tolist()
[0.0, 0.5, 1.0, 1.0, 0.25]

```
