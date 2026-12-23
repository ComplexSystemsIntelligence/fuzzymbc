> Methods shared by all static fuzzy models of the package (linearization, inversion). Solve hat y(x)=y^* for the input x[index] (book Section 2.5). The other inputs are fixed at the values in x.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.FuzzyModelMixin.html

# fuzzymbc.ts.FuzzyModelMixin

classfuzzymbc.ts.FuzzyModelMixin[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#FuzzyModelMixin)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Methods shared by all static fuzzy models of the package (linearization, inversion).

invert(*target*, *x*, *index*, *bounds=None*, *n_grid=400*, *prefer=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#FuzzyModelMixin.invert)

Solve $\hat y(\mathbf{x})=y^*$ for the input `x[index]` (book Section 2.5).

The other inputs are fixed at the values in `x`. The scalar equation is bracketed on a grid and refined by Brent’s method; when several solutions exist (non-monotonic model) the one closest to `prefer` (default: the current value `x[index]`) is returned. When the target is out of reach the bound with the smallest error is returned and `ok` is `False`.

Returns:

**value**[`float`](https://docs.python.org/3/builtins/functions.html#float), `ok`[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

linearize(*x0*, *method='taylor'*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/ts.html#FuzzyModelMixin.linearize)

Affine approximation $\hat y\approx\mathbf{J}\mathbf{x}+\mathbf{d}$ around `x0`.

Parameters:

**x0**(n,) [array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)

Operating point.

**method**{“taylor”, “lpv”}

`"taylor"`: first-order Taylor expansion of the whole model (the global interpretation, exact gradient). `"lpv"`: the interpolation of the local models frozen at `x0`, $\mathbf J=\sum_i\bar\beta_i(\mathbf z_0)\mathbf{a}_i$, $\mathbf d=\sum_i\bar\beta_i(\mathbf z_0)b_i$ (the local, LPV interpretation; meaningful for locally estimated consequents only).

Returns:

**J**(`q`, `n`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), `d`(q,) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)
