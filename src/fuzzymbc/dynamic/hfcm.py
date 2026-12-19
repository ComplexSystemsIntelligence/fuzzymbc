# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Hybrid Fuzzy Convolution Model (HFCM; book Sections 3.4, 4.6).

The HFCM is a Wiener-type block-oriented model: a gain-independent,
normalized impulse response model (IRM) filters the input,

.. math::
    v(k)=\sum_{j=1}^{N}h_j(\mathbf d)\,u(k-j),\qquad \sum_j h_j=1,

and a static fuzzy model maps the filtered input (and measured disturbances
or scheduling variables :math:`\mathbf d`) to the output,
:math:`\hat y(k)=f_s(v(k),\mathbf d)`. Because the IRM has unit gain, the
static part is the steady-state characteristic of the process, which can be
identified from steady-state data or a first-principles model, while the
IRM shape can come from residence-time knowledge (Abonyi, Nagy & Szeifert,
*Int. J. Systems Science* 31 (2000) 457–466).

Two predictors are provided:

* :meth:`HFCM.simulate` — the Wiener-type free-run prediction;
* :meth:`HFCM.predict_hybrid` — the series-parallel ("hybrid") prediction of
  the book, which corrects the model with the measured output through the
  inverse of the static map: :math:`u_s=f_s^{-1}(y(k))`,
  :math:`\hat y(k+1)=y(k)+K_s(y(k))\sum_j h_j\,(u(k+1-j)-u_s)`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares

from .base import DynamicModel

__all__ = ["ImpulseResponse", "FirstOrderIRM", "GammaIRM", "TabulatedIRM", "HFCM", "fit_gamma_irm"]


class ImpulseResponse:
    """Normalized (unit-gain) impulse response, optionally scheduled by ``d``."""

    def weights(self, n: int, dt: float, d=None) -> np.ndarray:  # pragma: no cover - abstract
        raise NotImplementedError


@dataclass
class FirstOrderIRM(ImpulseResponse):
    r"""First-order (CSTR) residence-time distribution :math:`h_j\propto e^{-j\Delta t/\tau(\mathbf d)}`.

    ``tau`` is a number or a callable of the scheduling vector, e.g. the
    residence time :math:`V/F` of a stirred tank.
    """

    tau: object = 1.0

    def weights(self, n, dt, d=None):
        tau = self.tau(d) if callable(self.tau) else float(self.tau)
        t = np.arange(n) * dt
        h = np.exp(-t / tau)
        return h / h.sum()


@dataclass
class GammaIRM(ImpulseResponse):
    r"""Second-order (two equal time constants) IRM :math:`h_j\propto p^2 t_j e^{-p t_j}`.

    ``p`` is a number or a callable of the scheduling vector (the book's
    water heater uses :math:`p=p_a(F/F_0)^{p_b}`).
    """

    p: object = 0.1

    def weights(self, n, dt, d=None):
        p = self.p(d) if callable(self.p) else float(self.p)
        t = np.arange(n) * dt
        h = p**2 * t * np.exp(-p * t)
        return h / h.sum()


@dataclass
class TabulatedIRM(ImpulseResponse):
    """Nonparametric IRM given by its coefficients (renormalized to unit gain)."""

    h: object = None

    def weights(self, n, dt, d=None):
        h = np.asarray(self.h, float)[:n]
        h = np.pad(h, (0, max(0, n - h.size)))
        return h / h.sum()


def fit_gamma_irm(irm, dt: float, p0: float = 0.05):
    """Fit :class:`GammaIRM` to a measured normalized impulse response (MATLAB ``irgen``/``irmfun``)."""
    irm = np.asarray(irm, float)
    irm = irm / irm.sum()
    t = np.arange(irm.size) * dt

    def res(p):
        h = p[0] ** 2 * t * np.exp(-p[0] * t)
        return h / h.sum() - irm

    return float(least_squares(res, [p0], bounds=(1e-6, np.inf)).x[0])


class HFCM(DynamicModel):
    r"""Hybrid fuzzy convolution model.

    Parameters
    ----------
    static : fitted model
        Static (steady-state) model with ``predict`` taking rows
        ``[v, d_1, ..., d_r]`` (a :class:`~fuzzymbc.ts.TSModel`; a zero-order
        model on a Ruspini grid is the linear interpolation of a tabulated
        steady-state characteristic).
    irm : ImpulseResponse
    n_irm : int
        Length :math:`N` of the convolution.
    dt : float
        Sampling time.

    Examples
    --------
    >>> import numpy as np
    >>> from fuzzymbc import TSModel
    >>> us = np.linspace(0, 1, 11)
    >>> static = TSModel(n_sets=11, order=0).fit(us[:, None], us ** 2)
    >>> m = HFCM(static, FirstOrderIRM(tau=5.0), n_irm=60, dt=1.0)
    >>> y = m.simulate(np.ones(100), u0=0.0)
    >>> round(float(y[-1]), 3)
    1.0
    """

    def __init__(self, static, irm: ImpulseResponse, n_irm: int = 100, dt: float = 1.0):
        self.static = static
        self.irm = irm
        self.n_irm = int(n_irm)
        self.dt = float(dt)

    # ----------------------------------------------------------- static part
    def _xs(self, v, d):
        d = np.zeros(0) if d is None else np.atleast_1d(np.asarray(d, float))
        return np.concatenate([[v], d])[None]

    def steady_state(self, us, d=None) -> float:
        """Steady-state output :math:`f_s(u_s,\\mathbf d)`."""
        return float(np.ravel(self.static.predict(self._xs(us, d)))[0])

    def steady_state_gain(self, us, d=None, method: str = "taylor") -> float:
        r"""Static gain :math:`K_s=\partial f_s/\partial u_s`."""
        if hasattr(self.static, "jacobian"):
            return float(self.static.jacobian(self._xs(us, d), method=method)[0, 0, 0])
        h = 1e-6
        return (self.steady_state(us + h, d) - self.steady_state(us - h, d)) / (2 * h)

    def inverse_static(self, y, d=None, prefer=None):
        """Steady-state input producing output ``y`` (:math:`f_s^{-1}`)."""
        return self.static.invert(y, self._xs(0.0 if prefer is None else prefer, d)[0], 0, prefer=prefer)[0]

    def weights(self, d=None):
        return self.irm.weights(self.n_irm, self.dt, d)

    # ---------------------------------------------------------- prediction
    def _history(self, u, u0):
        u = np.asarray(u, float).ravel()
        u0 = u[0] if u0 is None else float(u0)
        return np.concatenate([np.full(self.n_irm, u0), u])

    def filtered_input(self, u, d=None, u0=None):
        r""":math:`v(k)=\sum_{j=1}^N h_j u(k-j)` for every sample (``d`` may be a sequence)."""
        U = self._history(u, u0)
        T = len(U) - self.n_irm
        D = _seq(d, T)
        v = np.zeros(T)
        for k in range(T):
            h = self.weights(None if D is None else D[k])
            past = U[self.n_irm + k - 1::-1][:self.n_irm] if k + self.n_irm - 1 >= 0 else None
            v[k] = h @ past
        return v

    def simulate(self, u, d=None, u0=None):
        """Wiener-type free-run prediction :math:`\\hat y(k)=f_s(v(k),\\mathbf d(k))`."""
        v = self.filtered_input(u, d, u0)
        D = _seq(d, len(v))
        X = v[:, None] if D is None else np.column_stack([v, D])
        return np.ravel(self.static.predict(X))

    def predict_hybrid(self, u, y, d=None, u0=None):
        r"""Series-parallel (hybrid) one-step prediction of the book (eq. 3.66).

        :math:`\hat y(k+1)=y(k)+K_s\big(\sum_j h_ju(k+1-j)-u_s(k)\big)` with
        :math:`u_s(k)=f_s^{-1}(y(k))` and the local gain :math:`K_s` at
        :math:`u_s(k)`.
        """
        y = np.asarray(y, float).ravel()
        v = self.filtered_input(u, d, u0)
        D = _seq(d, len(v))
        out = y.copy()
        for k in range(len(y) - 1):
            dk = None if D is None else D[k + 1]
            us = self.inverse_static(y[k], dk, prefer=v[k])
            out[k + 1] = y[k] + self.steady_state_gain(us, dk) * (v[k + 1] - us)
        return out

    def forecast(self, y_hist, u_hist, u_future, d=None, mode: str = "hybrid"):
        r"""Prediction of :math:`y(k+1),\dots,y(k+H)` from the measured :math:`y(k)` (``y_hist[-1]``).

        ``mode="hybrid"``: series-parallel form, :math:`\hat y(k+j)=y(k)+K_s(u_s)
        \,(v(k+j)-u_s)` with :math:`u_s=f_s^{-1}(y(k))` (book eq. 5.48);
        ``mode="wiener"``: :math:`\hat y(k+j)=f_s(v(k+j))+[y(k)-f_s(v(k))]`
        (parallel model with a constant output correction). ``u_hist`` holds
        the past inputs in time order (``u_hist[-1]`` = :math:`u(k-1)`); it is
        padded with its first value when shorter than the IRM.
        """
        y_k = float(np.ravel(y_hist)[-1])
        uh = np.ravel(np.asarray(u_hist, float))
        uf = np.ravel(np.asarray(u_future, float))
        U = np.concatenate([np.full(max(0, self.n_irm - uh.size), uh[0]), uh, uf])
        h = self.weights(d)
        n0 = U.size - uf.size              # index of u(k)
        v = np.array([h @ U[n0 + j - 1::-1][:self.n_irm] for j in range(0, uf.size + 1)])  # v(k)..v(k+H)
        if mode == "wiener":
            fs = np.array([self.steady_state(vi, d) for vi in v])
            return fs[1:] + (y_k - fs[0])
        us = self.inverse_static(y_k, d, prefer=v[0])
        return y_k + self.steady_state_gain(us, d) * (v[1:] - us)

    def local_model(self, y_hist, u_hist, u_op, H: int, method: str = "taylor", d=None):
        """Local step response at the steady state that belongs to the current output.

        The operating point of a convolution model is its steady state: the
        input :math:`u_s=f_s^{-1}(y(k))` that would keep the current output;
        the local model is the impulse response scaled by the static gain there.
        """
        y_k = float(np.asarray(y_hist, float).reshape(-1)[-1])
        us = self.inverse_static(y_k, d, prefer=float(np.ravel(u_op)[0]))
        return self.step_response(us, d, n=H)[:, None, None], None

    def step_response(self, us, d=None, n=None):
        """Local step-response coefficients :math:`S_j=K_s\\sum_{l\\le j}h_l` at the operating point."""
        n = self.n_irm if n is None else n
        h = self.weights(d)
        S = np.cumsum(np.pad(h, (0, max(0, n - h.size)))[:n])
        return self.steady_state_gain(us, d) * S


def _seq(d, T):
    if d is None:
        return None
    d = np.asarray(d, float)
    if d.ndim == 0:
        return np.full((T, 1), float(d))
    if d.ndim == 1 and d.size == T:
        return d[:, None]
    if d.ndim == 1:
        return np.tile(d, (T, 1))
    return d
