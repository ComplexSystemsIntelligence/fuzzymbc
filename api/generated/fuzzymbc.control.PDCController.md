> PDC state feedback around the model equilibrium at the (SISO) set point. Rule gains, e.g. from fuzzymbc.analysis.pdc_gains(). Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.PDCController.html

# fuzzymbc.control.PDCController

classfuzzymbc.control.PDCController(*narx*, *gains*, *u_min=-inf*, *u_max=inf*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/pdc.html#PDCController)

Bases: [`Controller`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.Controller.html#fuzzymbc.control.Controller)

PDC state feedback around the model equilibrium at the (SISO) set point.

Parameters:

**narx**`fitted``FuzzyNARX` (`locally``identified``TS``model`)

**gains**(`c`, `m`, `n`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Rule gains, e.g. from [`fuzzymbc.analysis.pdc_gains()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.analysis.pdc_gains.html#fuzzymbc.analysis.pdc_gains).

**u_min, u_max**[`float`](https://docs.python.org/3/builtins/functions.html#float)

## Examples using `fuzzymbc.control.PDCController`

!

[Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/14_stability_pdc/plot_01_pdc_design.html)

Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)
