> Bounds on the local gradients g_s of selected simplices. lower / upper are per-input bounds (None entries: unbounded) or callables f(s) -> bounds of the simplex index.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.gradient_constraints.html

# fuzzymbc.mmf.gradient_constraints

fuzzymbc.mmf.gradient_constraints(*model*, *lower=None*, *upper=None*, *simplices=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/mmf.html#gradient_constraints)

Bounds on the local gradients $\mathbf{g}_s$ of selected simplices.

`lower`/`upper` are per-input bounds (`None` entries: unbounded) or callables `f(s)->bounds` of the simplex index.
