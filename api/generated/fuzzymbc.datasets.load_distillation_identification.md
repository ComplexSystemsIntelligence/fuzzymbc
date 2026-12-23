> Closed-loop identification data of the distillation column (10 000 samples, 2 min), Example 4.3. u: reflux and boilup [L, V]; y: top and bottom impurities [1 - x_D, x_B];

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_distillation_identification.html

# fuzzymbc.datasets.load_distillation_identification

fuzzymbc.datasets.load_distillation_identification()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/datasets.html#load_distillation_identification)

Closed-loop identification data of the distillation column (10 000 samples, 2 min), Example 4.3.

`u`: reflux and boilup [L, V]; `y`: top and bottom impurities [1 - x_D, x_B]; `reference`: the randomly generated set points of the PI loops used during the experiment; `setpoint`: the reference sequence of the MPC experiment of Example 5.5. Simulated with Skogestad’s column A model.

The original file stores $\mathbf y(k+1)$ and $\mathbf u(k)$ in the same row; the loader shifts the inputs so that `u[k]` acts on `y[k+1]` (the convention of the package, $n_k=1$). With this alignment the local estimates reproduce the coefficients of the book’s MATLAB model (`fmodel.mat`) to five digits (see the test-suite).

## Examples using `fuzzymbc.datasets.load_distillation_identification`

!

[MIMO TS model of a high-purity distillation column (book Example 4.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/07_mimo/plot_01_distillation_identification.html)

MIMO TS model of a high-purity distillation column (book Example 4.3)

!

[Multivariable fuzzy MPC of a distillation column (book Example 5.5)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/11_multivariable_mpc/plot_01_distillation_mpc.html)

Multivariable fuzzy MPC of a distillation column (book Example 5.5)
