# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
"""Controller interface, closed-loop simulation and performance indices."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

import numpy as np

__all__ = ["Controller", "ClosedLoopResult", "simulate_closed_loop", "PIController", "FuzzyPIController",
           "History"]


class History:
    """Rolling buffers of past outputs and inputs (time order, newest last)."""

    def __init__(self, n: int, y0, u0):
        self.n = n
        self.y = deque([np.atleast_1d(np.asarray(y0, float))] * n, maxlen=n)
        self.u = deque([np.atleast_1d(np.asarray(u0, float))] * n, maxlen=n)

    def push_y(self, y):
        self.y.append(np.atleast_1d(np.asarray(y, float)))

    def push_u(self, u):
        self.u.append(np.atleast_1d(np.asarray(u, float)))

    @property
    def Y(self):
        return np.array(self.y)

    @property
    def U(self):
        return np.array(self.u)


class Controller:
    """Base class of discrete-time controllers.

    At sample ``k`` :meth:`step` receives the reference (a vector, or the
    future reference trajectory ``(H, q)`` for predictive controllers), the
    measured output and the measured disturbances, and returns ``u(k)``.
    """

    name = "controller"

    def reset(self, y0=None, u0=None):
        return self

    def step(self, r, y, d=None):  # pragma: no cover - abstract
        raise NotImplementedError

    preview: int = 1     # how many future reference samples the controller uses


@dataclass
class ClosedLoopResult:
    """Closed-loop simulation result with standard performance indices."""

    t: np.ndarray
    y: np.ndarray
    u: np.ndarray
    r: np.ndarray
    d: np.ndarray | None = None
    info: dict = field(default_factory=dict)
    label: str = ""

    @property
    def error(self):
        return self.r - self.y

    @property
    def ise(self):
        """Sum of squared errors over the samples, per output.

        A sample sum, in (output unit)^2; multiply by the sampling time for the
        integral in (output unit)^2 x (time unit)."""
        return np.sum(self.error**2, axis=0)

    @property
    def iae(self):
        """Sum of absolute errors over the samples, per output (multiply by the sampling time for the integral)."""
        return np.sum(np.abs(self.error), axis=0)

    @property
    def mse(self):
        return np.mean(self.error**2, axis=0)

    @property
    def total_variation(self):
        """Sum of absolute input moves (control effort smoothness), per input."""
        return np.sum(np.abs(np.diff(self.u, axis=0)), axis=0)

    def summary(self):
        return {"ISE": self.ise, "IAE": self.iae, "MSE": self.mse, "TV(u)": self.total_variation}


def simulate_closed_loop(process, controller: Controller, reference, disturbance=None, n_steps=None,
                         x0=None, u0=None, noise_std=0.0, random_state=None, measured_disturbance=True,
                         label="") -> ClosedLoopResult:
    """Simulate a sampled feedback loop.

    At each sample ``k``: measure ``y(k)`` (plus optional noise), compute
    ``u(k) = controller.step(r(k...k+H), y(k), d(k))``, apply it to the
    process for one sampling period with disturbance ``d(k)``.

    Parameters
    ----------
    process : Process
    controller : Controller
    reference : (T, q) or (T,) array
        Reference trajectory; predictive controllers receive the next
        ``controller.preview`` samples (the last value is repeated).
    disturbance : (T, r) array, optional
        Disturbance trajectory (default: the nominal ``process.d0``).
    measured_disturbance : bool
        Pass the disturbance to the controller (feedforward) or not.
    """
    rng = np.random.default_rng(random_state)
    R = np.asarray(reference, float)
    R = R[:, None] if R.ndim == 1 else R
    T = len(R) if n_steps is None else n_steps
    D = None
    if disturbance is not None:
        D = np.asarray(disturbance, float)
        D = D[:, None] if D.ndim == 1 else D
    process.reset(x0)
    y = np.atleast_1d(process.measure(None if D is None else D[0]))
    controller.reset(y, process.u0 if u0 is None else u0)
    Y, U, Ds = [], [], []
    H = max(int(getattr(controller, "preview", 1)), 1)
    for k in range(T):
        dk = None if D is None else D[k]
        y = np.atleast_1d(process.measure(dk))
        ym = y + noise_std * rng.standard_normal(y.shape) if noise_std else y
        idx = np.minimum(np.arange(k, k + H), len(R) - 1)
        rk = R[idx] if H > 1 else R[min(k, len(R) - 1)]
        u = np.atleast_1d(controller.step(rk, ym, dk if measured_disturbance else None))
        u = process.clip_input(u)
        Y.append(y)
        U.append(u)
        Ds.append(process.d0 if dk is None else dk)
        process.step(u, dk)
    t = np.arange(T) * process.dt
    return ClosedLoopResult(t, np.array(Y), np.array(U), R[:T], np.array(Ds),
                            info=getattr(controller, "info", {}), label=label or getattr(controller, "name", ""))


class PIController(Controller):
    r"""Discrete PI controller in velocity form (book eq. 5.31).

    :math:`u(k)=u(k-1)+q_0e(k)+q_1e(k-1)` with :math:`q_0=K(1+\Delta t/T_i)`,
    :math:`q_1=-K`, with anti-windup by input clipping.
    """

    name = "PI"

    def __init__(self, K, Ti, dt, u_min=-np.inf, u_max=np.inf):
        self.K, self.Ti, self.dt = np.atleast_1d(K), np.atleast_1d(Ti), dt
        self.u_min, self.u_max = u_min, u_max

    def reset(self, y0=None, u0=None):
        self.u = np.atleast_1d(np.asarray(u0, float)).copy() if u0 is not None else np.zeros_like(self.K)
        self.e1 = np.zeros_like(self.u)
        return self

    def step(self, r, y, d=None):
        e = np.atleast_1d(r) - np.atleast_1d(y)
        q0 = self.K * (1 + self.dt / self.Ti)
        self.u = np.clip(self.u + q0 * e - self.K * self.e1, self.u_min, self.u_max)
        self.e1 = e
        return self.u.copy()


class FuzzyPIController(Controller):
    r"""Fuzzy PI-type controller in velocity form (book Chapter 10).

    .. math::
        u(k)=u(k-1)+K_{\Delta u}\,f\bigl(K_e\,e(k),\ K_{\Delta e}\,\Delta e(k)\bigr),

    where :math:`f` is a fuzzy system with two inputs, the scaled control error
    and its change, and one output, the scaled change of the manipulated
    variable (for example a Mamdani rule table built with
    :mod:`fuzzymbc.fuzzy`). The scaling factors play the role of the gains of a
    PI controller; input clipping is the anti-windup. Single input, single output.
    """

    name = "fuzzy PI"

    def __init__(self, fuzzy_system, Ke, Kde, Kdu, u_min=-np.inf, u_max=np.inf):
        self.fuzzy_system = fuzzy_system
        self.Ke, self.Kde, self.Kdu = float(Ke), float(Kde), float(Kdu)
        self.u_min, self.u_max = u_min, u_max

    def reset(self, y0=None, u0=None):
        self.u = np.atleast_1d(np.asarray(u0, float)).copy() if u0 is not None else np.zeros(1)
        self.e1 = None
        return self

    def step(self, r, y, d=None):
        e = float(np.atleast_1d(r)[0] - np.atleast_1d(y)[0])
        de = 0.0 if self.e1 is None else e - self.e1
        x = np.clip([self.Ke * e, self.Kde * de], -1.0, 1.0)
        du = self.Kdu * float(np.ravel(self.fuzzy_system.predict([x]))[0])
        self.u = np.clip(self.u + du, self.u_min, self.u_max)
        self.e1 = e
        return self.u.copy()
