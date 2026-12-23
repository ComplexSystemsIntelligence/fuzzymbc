> Rule base defined on one-dimensional fuzzy partitions. One partition per antecedent variable. Index of the fuzzy set of each variable in each rule (0-based);

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.RuleAntecedent.html

# fuzzymbc.membership.RuleAntecedent

classfuzzymbc.membership.RuleAntecedent(*partitions*, *rules=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#RuleAntecedent)

Bases: [`Antecedent`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Antecedent.html#fuzzymbc.membership.Antecedent)

Rule base defined on one-dimensional fuzzy partitions.

Parameters:

**partitions**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`Partition`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Partition.html#fuzzymbc.membership.Partition)

One partition per antecedent variable.

**rules**(`c`, `n_z`) [array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Index of the fuzzy set of each variable in each rule (0-based); `-1` means the variable does not appear in the rule (“don’t care”, the `0` entries of the MATLAB `R` matrix). `None` builds the full grid (all combinations), the first variable changing slowest.

Examples

```
>>> ant = RuleAntecedent([Partition.uniform(0, 1, 2), Partition.uniform(0, 1, 3)])
>>> ant.n_rules, ant.firing([[0.5, 0.25]]).sum().round(12)
(6, np.float64(1.0))

```

classmethodgrid(*Z*, *n_sets*, *names=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#RuleAntecedent.grid)

Ruspini grid spanning the data range (MATLAB `gridinit`).
