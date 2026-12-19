# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
"""Common interface of the simulated processes (plants) used in the case studies."""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import fsolve

__all__ = ["Process", "DiscreteProcess"]


class Process:
    r"""Continuous-time process :math:`\dot{\mathbf x}=f(\mathbf x,\mathbf u,\mathbf d)`, sampled with zero-order hold.

    Subclasses define :meth:`rhs`, :meth:`output`, ``dt`` (sampling time),
    ``u0``/``d0`` (nominal input and disturbance), and optionally
    ``u_min``/``u_max``, ``input_names``, ``output_names``, ``time_unit``.
    """

    dt: float = 1.0
    u0: np.ndarray
    d0: np.ndarray = np.zeros(0)
    u_min = None
    u_max = None
    input_names: list = ["u"]
    output_names: list = ["y"]
    disturbance_names: list = []
    time_unit: str = "s"
    stiff: bool = False

    def __init__(self, x0=None):
        self.reset(x0)

    # -------------------------------------------------------------- model
    def rhs(self, t, x, u, d):  # pragma: no cover - abstract
        raise NotImplementedError

    def output(self, x, d=None):  # pragma: no cover - abstract
        raise NotImplementedError

    # --------------------------------------------------------- simulation
    def steady_state_state(self, u=None, d=None, x_guess=None):
        """Equilibrium state for constant ``u`` and ``d``."""
        u = self.u0 if u is None else np.atleast_1d(np.asarray(u, float))
        d = self.d0 if d is None else np.atleast_1d(np.asarray(d, float))
        x_guess = self.x_nominal() if x_guess is None else x_guess
        x = fsolve(lambda x: self.rhs(0.0, x, u, d), x_guess, xtol=1e-12)
        return x

    def x_nominal(self):
        return np.asarray(self.x, float).copy()

    def steady_state(self, u=None, d=None, x_guess=None):
        """Equilibrium output for constant ``u`` and ``d``."""
        d_ = self.d0 if d is None else np.atleast_1d(np.asarray(d, float))
        return self.output(self.steady_state_state(u, d, x_guess), d_)

    def reset(self, x0=None):
        """Reset the state (default: the nominal steady state)."""
        self.x = self.initial_state() if x0 is None else np.asarray(x0, float).copy()
        self.t = 0.0
        return self

    def initial_state(self):  # pragma: no cover - abstract
        raise NotImplementedError

    def clip_input(self, u):
        u = np.atleast_1d(np.asarray(u, float))
        if self.u_min is not None:
            u = np.maximum(u, self.u_min)
        if self.u_max is not None:
            u = np.minimum(u, self.u_max)
        return u

    def step(self, u, d=None):
        """Apply ``u`` (zero-order hold) for one sampling period; returns the new output."""
        u = self.clip_input(u)
        d = self.d0 if d is None else np.atleast_1d(np.asarray(d, float))
        sol = solve_ivp(lambda t, x: self.rhs(t, x, u, d), (0.0, self.dt), self.x,
                        method="BDF" if self.stiff else "LSODA", rtol=1e-8, atol=1e-10,
                        jac=getattr(self, "_jac", None) and (lambda t, x: self._jac(t, x, u, d)))
        self.x = sol.y[:, -1]
        self.t += self.dt
        return self.output(self.x, d)

    def measure(self, d=None):
        d = self.d0 if d is None else np.atleast_1d(np.asarray(d, float))
        return self.output(self.x, d)

    def simulate(self, u, d=None, x0=None, noise_std=0.0, random_state=None):
        """Open-loop simulation; ``y[k]`` is measured at the start of period ``k`` (before ``u[k]`` acts).

        Returns
        -------
        y : (T, q) array
        """
        rng = np.random.default_rng(random_state)
        U = np.asarray(u, float)
        U = U[:, None] if U.ndim == 1 else U
        D = None if d is None else np.asarray(d, float)
        if D is not None and D.ndim == 1:
            D = D[:, None] if len(D) == len(U) and len(self.d0) == 1 else np.tile(D, (len(U), 1))
        self.reset(x0)
        Y = []
        for k in range(len(U)):
            dk = None if D is None else D[k]
            Y.append(np.atleast_1d(self.measure(dk)))
            self.step(U[k], dk)
        Y = np.array(Y)
        if noise_std:
            Y = Y + noise_std * rng.standard_normal(Y.shape)
        return Y

    def to_control(self, name=None):
        """The process as a continuous-time :class:`control.NonlinearIOSystem` (states, inputs, outputs)."""
        import control

        nu, nd = len(np.atleast_1d(self.u0)), len(np.atleast_1d(self.d0))

        def upd(t, x, ud, params):
            return self.rhs(t, x, ud[:nu], ud[nu:nu + nd] if nd else self.d0)

        def out(t, x, ud, params):
            return np.atleast_1d(self.output(x, ud[nu:nu + nd] if nd else self.d0))

        return control.nlsys(upd, out, states=len(self.x), inputs=list(self.input_names) + list(self.disturbance_names),
                             outputs=list(self.output_names), name=name or type(self).__name__)


class DiscreteProcess(Process):
    """Process given directly in discrete time, :math:`\\mathbf x(k+1)=f(\\mathbf x(k),\\mathbf u(k),\\mathbf d(k))`."""

    def update(self, x, u, d):  # pragma: no cover - abstract
        raise NotImplementedError

    def step(self, u, d=None):
        u = self.clip_input(u)
        d = self.d0 if d is None else np.atleast_1d(np.asarray(d, float))
        self.x = np.asarray(self.update(self.x, u, d), float)
        self.t += self.dt
        return self.output(self.x, d)

    def rhs(self, t, x, u, d):
        return self.update(x, u, d) - x

    def steady_state_state(self, u=None, d=None, x_guess=None):
        u = self.u0 if u is None else np.atleast_1d(np.asarray(u, float))
        d = self.d0 if d is None else np.atleast_1d(np.asarray(d, float))
        x_guess = self.x_nominal() if x_guess is None else x_guess
        return fsolve(lambda x: self.update(x, u, d) - x, x_guess, xtol=1e-12)
