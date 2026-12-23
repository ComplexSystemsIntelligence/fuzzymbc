> Rules with Gaussian product antecedents, e.g. projected fuzzy clusters. β_i(z)=w_iprod_jexp(-tfrac12(z_j-v_ij)^2/σ_ij^2).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.GaussianAntecedent.html

# fuzzymbc.membership.GaussianAntecedent

classfuzzymbc.membership.GaussianAntecedent(*centers*, *sigmas*, *weights=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/membership.html#GaussianAntecedent)

Bases: [`Antecedent`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Antecedent.html#fuzzymbc.membership.Antecedent)

Rules with Gaussian product antecedents, e.g. projected fuzzy clusters.

$\beta_i(\mathbf{z})=w_i\prod_j\exp(-\tfrac12(z_j-v_{ij})^2/\sigma_{ij}^2)$.
