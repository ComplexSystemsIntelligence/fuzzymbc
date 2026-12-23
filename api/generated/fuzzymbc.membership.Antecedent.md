> Base class of rule antecedents (the if parts of a rule base). (Normalized) degrees of fulfillment barβ_i(z_k), shape (N, c). Gradient of the normalized firing strengths, shape (N, c, n_z).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Antecedent.html

# fuzzymbc.membership.Antecedent

classfuzzymbc.membership.Antecedent[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Antecedent)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Base class of rule antecedents (the *if* parts of a rule base).

firing(*Z*, *normalize=True*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Antecedent.firing)

(Normalized) degrees of fulfillment $\bar\beta_i(\mathbf{z}_k)$, shape `(N,c)`.

firing_gradient(*Z*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#Antecedent.firing_gradient)

Gradient of the normalized firing strengths, shape `(N,c,n_z)`.

$\partial\bar\beta_i/\partial z_j=(\partial\beta_i/\partial z_j
-\bar\beta_i\sum_l\partial\beta_l/\partial z_j)/\sum_l\beta_l$.
