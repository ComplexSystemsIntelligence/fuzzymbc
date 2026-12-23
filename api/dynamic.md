> Dynamic fuzzy models: NARX, block-oriented (HFCM, fuzzy Hammerstein) and local ARX models. ARX models, fuzzy NARX, hybrid fuzzy convolution models, fuzzy Hammerstein models.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/dynamic.html

# `fuzzymbc.dynamic`

Dynamic fuzzy models: NARX, block-oriented (HFCM, fuzzy Hammerstein) and local ARX models.

ARX models, fuzzy NARX, hybrid fuzzy convolution models, fuzzy Hammerstein models.

## Classes

| [`DynamicModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.DynamicModel.html#fuzzymbc.dynamic.DynamicModel)() | Mixin with the shared interface and generic fallbacks of the dynamic models. |
|---|---|
| [`ARXModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.ARXModel.html#fuzzymbc.dynamic.ARXModel)(A, B, c[, nk]) | Affine MIMO ARX model (a local linear model of a fuzzy model). |
| [`FuzzyNARX`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.FuzzyNARX.html#fuzzymbc.dynamic.FuzzyNARX)([model, na, nb, nk, scheduling, ...]) | NARX model with a fuzzy (or any) static regressor. |
| [`FuzzyHammerstein`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.FuzzyHammerstein.html#fuzzymbc.dynamic.FuzzyHammerstein)([cores, na, nb, nk, ...]) | Fuzzy Hammerstein model with a Ruspini input partition. |
| [`HFCM`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.HFCM.html#fuzzymbc.dynamic.HFCM)(static, irm[, n_irm, dt]) | Hybrid fuzzy convolution model. |
| [`FirstOrderIRM`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.FirstOrderIRM.html#fuzzymbc.dynamic.FirstOrderIRM)([tau]) | First-order (CSTR) residence-time distribution $h_j\propto e^{-j\Delta t/\tau(\mathbf d)}$. |
| [`GammaIRM`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.GammaIRM.html#fuzzymbc.dynamic.GammaIRM)([p]) | Second-order (two equal time constants) IRM $h_j\propto p^2 t_j e^{-p t_j}$. |
| [`TabulatedIRM`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.TabulatedIRM.html#fuzzymbc.dynamic.TabulatedIRM)([h]) | Nonparametric IRM given by its coefficients (renormalized to unit gain). |

## Functions

| [`fit_gamma_irm`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.fit_gamma_irm.html#fuzzymbc.dynamic.fit_gamma_irm)(irm, dt[, p0]) | Fit [`GammaIRM`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.GammaIRM.html#fuzzymbc.dynamic.GammaIRM)to a measured normalized impulse response (MATLAB `irgen`/`irmfun`). |
|---|---|
| [`make_regressors`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.make_regressors.html#fuzzymbc.dynamic.make_regressors)(y, u, na, nb[, nk]) | Regressor matrix of a NARX model. |
| [`regressor_names`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.regressor_names.html#fuzzymbc.dynamic.regressor_names)(na, nb[, nk, n_outputs, ...]) | Names of the regressors in the order of [`make_regressors()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.make_regressors.html#fuzzymbc.dynamic.make_regressors), e.g. `"y(k-1)"`. |
