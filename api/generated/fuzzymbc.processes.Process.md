> Continuous-time process dotmathbf x=f(mathbf x,mathbf u,mathbf d), sampled with zero-order hold.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.Process.html

# fuzzymbc.processes.Process

classfuzzymbc.processes.Process(*x0=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#Process)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Continuous-time process $\dot{\mathbf x}=f(\mathbf x,\mathbf u,\mathbf d)$, sampled with zero-order hold.

Subclasses define `rhs()`, `output()`, `dt` (sampling time), `u0`/`d0` (nominal input and disturbance), and optionally `u_min`/`u_max`, `input_names`, `output_names`, `time_unit`.

d0=array(,dtype=float64)

reset(*x0=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#Process.reset)

Reset the state (default: the nominal steady state).

simulate(*u*, *d=None*, *x0=None*, *noise_std=0.0*, *random_state=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#Process.simulate)

Open-loop simulation; `y[k]` is measured at the start of period `k` (before `u[k]` acts).

Returns:

**y**(`T`, `q`) [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

steady_state(*u=None*, *d=None*, *x_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#Process.steady_state)

Equilibrium output for constant `u` and `d`.

steady_state_state(*u=None*, *d=None*, *x_guess=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#Process.steady_state_state)

Equilibrium state for constant `u` and `d`.

step(*u*, *d=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#Process.step)

Apply `u` (zero-order hold) for one sampling period; returns the new output.

to_control(*name=None*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/base.html#Process.to_control)

The process as a continuous-time [`control.NonlinearIOSystem`](https://python-control.readthedocs.io/en/latest/generated/control.NonlinearIOSystem.html#control.NonlinearIOSystem) (states, inputs, outputs).
