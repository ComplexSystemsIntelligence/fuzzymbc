> Steady state, steady-state gain and local poles (LPV and Taylor) along a grid of steady-state inputs.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.operating_point_analysis.html

# fuzzymbc.analysis.operating_point_analysis

fuzzymbc.analysis.operating_point_analysis(*narx*, *us_grid*, *input_index=0*, *u_nominal=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/analysis/stability.html#operating_point_analysis)

Steady state, steady-state gain and local poles (LPV and Taylor) along a grid of steady-state inputs.

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

Columns `u_s`, `y_s`, `gain` (derivative of the steady-state curve), `gain_lpv`, `gain_taylor` (static gains of the extracted local models) and the largest pole magnitudes of both local models.

## Examples using `fuzzymbc.analysis.operating_point_analysis`

!

[Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_02_hammerstein_local_global.html)

Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2)

!

[Identification of a Hammerstein system with prior knowledge (book Example 4.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_02_hammerstein_prior.html)

Identification of a Hammerstein system with prior knowledge (book Example 4.2)
