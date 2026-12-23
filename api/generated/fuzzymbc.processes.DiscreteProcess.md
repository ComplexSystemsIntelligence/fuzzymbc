> Process given directly in discrete time, mathbf x(k+1)=f(mathbf x(k),mathbf u(k),mathbf d(k)). Equilibrium state for constant u and d. Apply u (zero-order hold) for one sampling period; returns the new output.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DiscreteProcess.html

# fuzzymbc.processes.DiscreteProcess

classfuzzymbc.processes.DiscreteProcess(*x0=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#DiscreteProcess)

Bases: [`Process`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.Process.html#fuzzymbc.processes.Process)

Process given directly in discrete time, $\mathbf x(k+1)=f(\mathbf x(k),\mathbf u(k),\mathbf d(k))$.

steady_state_state(*u=None*, *d=None*, *x_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#DiscreteProcess.steady_state_state)

Equilibrium state for constant `u` and `d`.

step(*u*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#DiscreteProcess.step)

Apply `u` (zero-order hold) for one sampling period; returns the new output.
