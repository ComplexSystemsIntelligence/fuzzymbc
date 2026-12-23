> Rank the rules of a fitted TSModel by OLS on the weighted regressors. The candidate regressors of rule i are barβ_i(mathbf z)[mathbf x^T 1];

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.identify.rule_reduction_ols.html

# fuzzymbc.identify.rule_reduction_ols

fuzzymbc.identify.rule_reduction_ols(*model*, *X*, *y*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/identify/structure.html#rule_reduction_ols)

Rank the rules of a fitted [`TSModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.TSModel.html#fuzzymbc.ts.TSModel) by OLS on the weighted regressors.

The candidate regressors of rule $i$ are $\bar\beta_i(\mathbf z)[\mathbf x^T\ 1]$; the summed ERR of each rule measures its contribution, small values indicate redundant rules.

## Examples using `fuzzymbc.identify.rule_reduction_ols`

!

[Regressor and rule selection by orthogonal least squares (book Section 4.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_03_ols_structure.html)

Regressor and rule selection by orthogonal least squares (book Section 4.3)
