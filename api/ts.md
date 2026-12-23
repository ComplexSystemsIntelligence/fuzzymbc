> Takagi–Sugeno fuzzy models (book Sections 2.2, 2.5, 2.6, 4.2–4.4). A (static) TS fuzzy model consists of c rules where z (antecedent or scheduling variables) is a subset of the inputs x.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/ts.html

# `fuzzymbc.ts`

Takagi–Sugeno fuzzy models (book Sections 2.2, 2.5, 2.6, 4.2–4.4).

A (static) TS fuzzy model consists of $c$ rules

$$
R_i:\ \text{If } z_1 \text{ is } A_{i,1} \text{ and } \dots \text{ and } z_{n_z}
\text{ is } A_{i,n_z} \text{ then } \hat y_i=\mathbf{a}_i^T\mathbf{x}+b_i ,
$$

where $\mathbf{z}$ (antecedent or *scheduling* variables) is a subset of the inputs $\mathbf{x}$. The output is the fuzzy mean $\hat y=\sum_i\bar\beta_i(\mathbf{z})(\mathbf{a}_i^T\mathbf{x}+b_i)$. Zero-order models have constant consequents ($\mathbf{a}_i=\mathbf 0$).

[`TSModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.TSModel.html#fuzzymbc.ts.TSModel) is a scikit-learn regressor; in addition it offers what model-based control needs: local models, the Jacobian under the two interpretations of the book (Taylor expansion vs. LPV interpolation of local models), linearization at an operating point and numerical inversion.

Grid and clustering-based TS models, local/global/combined consequent estimation, linearization and inversion.

## Classes

| [`TSModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.TSModel.html#fuzzymbc.ts.TSModel)([antecedent, n_sets, n_rules, ...]) | Takagi–Sugeno fuzzy model (zero- or first-order, MISO or MIMO). |
|---|---|
| [`FuzzyModelMixin`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.ts.FuzzyModelMixin.html#fuzzymbc.ts.FuzzyModelMixin)() | Methods shared by all static fuzzy models of the package (linearization, inversion). |
