> Fuzzy PI-type controller in velocity form (book Chapter 10). where f is a fuzzy system with two inputs, the scaled control error and its change, and one output, the scaled change of the manipulated variable (for example a Mamdani…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyPIController.html

# fuzzymbc.control.FuzzyPIController

classfuzzymbc.control.FuzzyPIController(*fuzzy_system*, *Ke*, *Kde*, *Kdu*, *u_min=-inf*, *u_max=inf*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/base.html#FuzzyPIController)

Bases: [`Controller`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.Controller.html#fuzzymbc.control.Controller)

Fuzzy PI-type controller in velocity form (book Chapter 10).

$$
u(k)=u(k-1)+K_{\Delta u}\,f\bigl(K_e\,e(k),\ K_{\Delta e}\,\Delta e(k)\bigr),
$$

where $f$ is a fuzzy system with two inputs, the scaled control error and its change, and one output, the scaled change of the manipulated variable (for example a Mamdani rule table built with `fuzzymbc.fuzzy`). The scaling factors play the role of the gains of a PI controller; input clipping is the anti-windup. Single input, single output.

## Examples using `fuzzymbc.control.FuzzyPIController`

!

[A fuzzy PI controller in the loop](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_00_fuzzy_pi_control.html)

A fuzzy PI controller in the loop
