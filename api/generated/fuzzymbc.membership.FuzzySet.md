> A one-dimensional fuzzy set. (a, b, c, d) for trapezoids (triangles have b == c), (center, sigma) for Gaussians. Linguistic label ("small", "medium" …).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.FuzzySet.html

# fuzzymbc.membership.FuzzySet

classfuzzymbc.membership.FuzzySet(*kind*, *params*, *label=''*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#FuzzySet)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A one-dimensional fuzzy set.

Parameters:

**kind**{“trapezoid”, “gaussian”}

**params**[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)

`(a,b,c,d)` for trapezoids (triangles have `b==c`), `(center,sigma)` for Gaussians.

**label**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Linguistic label (`"small"`, `"medium"` …).

propertycore

Center of the core (the most typical value).

to_mf()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#FuzzySet.to_mf)

The equivalent `fuzzymbc.fuzzy.MembershipFunction`.
