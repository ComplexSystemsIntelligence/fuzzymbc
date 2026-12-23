> Membership functions, one-dimensional fuzzy partitions and rule antecedents. Notation (book, Chapter 2): a rule base of c rules is defined on the antecedent (scheduling) vector z∈mathbbR^n_z;

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/membership.html

# `fuzzymbc.membership`

Membership functions, one-dimensional fuzzy partitions and rule antecedents.

Notation (book, Chapter 2): a rule base of $c$ rules is defined on the antecedent (scheduling) vector $\mathbf{z}\in\mathbb{R}^{n_z}$; the degree of fulfillment of rule $i$ is $\beta_i(\mathbf{z})=\prod_j A_{i,j}(z_j)$ and the normalized degree of fulfillment is $\bar\beta_i=\beta_i/\sum_l\beta_l$.

The classes return the *normalized* firing strengths with shape `(n_samples,n_rules)` and their gradients with respect to $\mathbf{z}$ with shape `(n_samples,n_rules,n_z)`; these are what the linearization (Taylor expansion) of a fuzzy model needs.

Trapezoidal and Gaussian fuzzy sets, Ruspini partitions, grid and Gaussian rule antecedents.

## Classes

| [`FuzzySet`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.FuzzySet.html#fuzzymbc.membership.FuzzySet)(kind, params[, label]) | A one-dimensional fuzzy set. |
|---|---|
| [`Partition`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Partition.html#fuzzymbc.membership.Partition)([sets, name]) | Fuzzy partition of one variable: an ordered list of [`FuzzySet`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.FuzzySet.html#fuzzymbc.membership.FuzzySet). |
| [`Antecedent`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Antecedent.html#fuzzymbc.membership.Antecedent)() | Base class of rule antecedents (the *if* parts of a rule base). |
| [`RuleAntecedent`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.RuleAntecedent.html#fuzzymbc.membership.RuleAntecedent)(partitions[, rules]) | Rule base defined on one-dimensional fuzzy partitions. |
| [`GaussianAntecedent`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.GaussianAntecedent.html#fuzzymbc.membership.GaussianAntecedent)(centers, sigmas[, weights]) | Rules with Gaussian product antecedents, e.g. projected fuzzy clusters. |

## Functions

| [`trapezoid`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.trapezoid.html#fuzzymbc.membership.trapezoid)(x, a, b, c, d) | Trapezoidal membership function $\mathrm{trap}(x;a,b,c,d)$. |
|---|---|
| [`trapezoid_derivative`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.trapezoid_derivative.html#fuzzymbc.membership.trapezoid_derivative)(x, a, b, c, d) | Derivative of [`trapezoid()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.trapezoid.html#fuzzymbc.membership.trapezoid) (right derivative at the breakpoints). |
| [`gaussian`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.gaussian.html#fuzzymbc.membership.gaussian)(x, center, sigma) | Gaussian membership $\exp(-\tfrac12(x-v)^2/\sigma^2)$. |
