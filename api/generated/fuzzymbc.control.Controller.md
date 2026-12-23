> Base class of discrete-time controllers. At sample k step() receives the reference (a vector, or the future reference trajectory (H, q) for predictive controllers), the measured output and the measured disturbances, and returns…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.Controller.html

# fuzzymbc.control.Controller

classfuzzymbc.control.Controller[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/base.html#Controller)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Base class of discrete-time controllers.

At sample `k``step()` receives the reference (a vector, or the future reference trajectory `(H,q)` for predictive controllers), the measured output and the measured disturbances, and returns `u(k)`.
