> Inverse fuzzy model based control in an IMC structure. For a NARX model y(k+1)=f(…,u(k),…) (n_k=1) the control signal solves f(…,u(k),…)=w_f(k)-e_f(k), where w_f is the filtered reference and e_f the filtered difference between…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.InverseModelController.html

# fuzzymbc.control.InverseModelController

classfuzzymbc.control.InverseModelController(*model*, *reference_filter=0.6*, *error_filter=0.6*, *internal_model='parallel'*, *u_min=-inf*, *u_max=inf*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/inverse.html#InverseModelController)

Bases: [`Controller`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.Controller.html#fuzzymbc.control.Controller)

Inverse fuzzy model based control in an IMC structure.

For a NARX model $y(k+1)=f(\dots,u(k),\dots)$ ($n_k=1$) the control signal solves $f(\dots,u(k),\dots)=w_f(k)-e_f(k)$, where $w_f$ is the filtered reference and $e_f$ the filtered difference between the process output and the output of the internal model running in parallel with the process (book Fig. 5.4).

Parameters:

**model**`FuzzyNARX`

Fitted model; its static part must provide `invert`.

**reference_filter, error_filter**[`float`](https://docs.python.org/3/builtins/functions.html#float)`in` [0, 1)

First-order filter coefficients: `x_f<-a*x_f+(1-a)*x` (the book uses $\alpha=0.4$, i.e. `a=0.6`).

**internal_model**{“parallel”, “measured”}

Regressors of the inverse: outputs of the parallel internal model (IMC) or the measured outputs (direct inverse control).

**u_min, u_max**[`float`](https://docs.python.org/3/builtins/functions.html#float)

## Examples using `fuzzymbc.control.InverseModelController`

!

[Inverse MMF-model based IMC of the pH process (book Example 5.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_01_ph_mmf_imc.html)

Inverse MMF-model based IMC of the pH process (book Example 5.1)

!

[Inverse fuzzy model based control of a liquid level process (book Example 5.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_02_liquid_level_inverse.html)

Inverse fuzzy model based control of a liquid level process (book Example 5.2)
