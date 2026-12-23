> Linear (in)equality constraints on a parameter vector. A @ theta <= b, Aeq @ theta == beq and lb <= theta <= ub. Constraint sets can be combined with +.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.LinearConstraints.html

# fuzzymbc.identify.LinearConstraints

classfuzzymbc.identify.LinearConstraints(*A=<factory>*, *b=<factory>*, *Aeq=<factory>*, *beq=<factory>*, *lb=None*, *ub=None*, *names=<factory>*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/consequents.html#LinearConstraints)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Linear (in)equality constraints on a parameter vector.

`A@theta<=b`, `Aeq@theta==beq` and `lb<=theta<=ub`. Constraint sets can be combined with `+`.

violation(*theta*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/consequents.html#LinearConstraints.violation)

Largest constraint violation at `theta` (0 if feasible).
