> Fuzzy partition of one variable: an ordered list of FuzzySet. Memberships of x in every set, shape (n, n_sets). Triangular partition of unity (Ruspini partition) with the given cores.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Partition.html

# fuzzymbc.membership.Partition

classfuzzymbc.membership.Partition(*sets=<factory>*, *name=''*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Partition)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Fuzzy partition of one variable: an ordered list of [`FuzzySet`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.FuzzySet.html#fuzzymbc.membership.FuzzySet).

membership(*x*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Partition.membership)

Memberships of `x` in every set, shape `(n,n_sets)`.

classmethodruspini(*cores*, *name=''*, *labels=None*, *shoulders=True*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Partition.ruspini)

Triangular partition of unity (Ruspini partition) with the given cores.

Neighbouring triangles cross at 0.5 and the memberships sum to one everywhere inside `[cores[0],cores[-1]]`. With `shoulders=True` the first and the last set are extended to $\mp\infty$ (the model saturates instead of extrapolating its outer rules).

Examples

```
>>> p = Partition.ruspini([0.0, 1.0, 2.0])
>>> np.round(p.membership([0.25, 1.5]), 2).tolist()
[[0.75, 0.25, 0.0], [0.0, 0.5, 0.5]]

```

to_variable(*name=None*, *universe=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Partition.to_variable)

The equivalent `fuzzymbc.fuzzy.LinguisticVariable`.

classmethodtrapezoids(*params*, *name=''*, *labels=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Partition.trapezoids)

Partition from a list of `(a,b,c,d)` tuples (MATLAB `mf{j}` rows).

classmethoduniform(*xmin*, *xmax*, *n*, *name=''*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Partition.uniform)

Ruspini partition with `n` equidistant cores on `[xmin,xmax]`.
