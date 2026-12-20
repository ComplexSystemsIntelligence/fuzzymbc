# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Fuzzy Hammerstein (FH) models (book Sections 3.5, 4.7).

A fuzzy Hammerstein model is a static fuzzy input nonlinearity followed by
linear dynamics,

.. math::
    v(k)=f(u(k))=\sum_{l=1}^{L}\mu_l(u(k))\,d_l,\qquad
    y(k)=\sum_{i=1}^{n_a}a_i\,y(k-i)+\sum_{j=0}^{n_b-1}b_j\,v(k-n_k-j),

with a Ruspini partition :math:`\mu_l` of the input. Normalizing the linear
part to unit static gain, :math:`\sum_jb_j=1-\sum_ia_i`, makes :math:`f` the
steady-state characteristic of the process, so prior knowledge
(monotonicity, ranges) enters as linear constraints on :math:`d_l`
(Abonyi, Babuška, Ayala Botto, Szeifert & Nagy, *Ind. Eng. Chem. Res.* 39
(2000) 4302–4314). Equivalently, the FH model is a TS model whose rules
share the same autoregressive coefficients.

Two identification algorithms are implemented:

* ``"alternating"`` — alternate between a (constrained) least-squares fit of
  the linear part for fixed :math:`d_l` and a quadratic program for
  :math:`d_l` with monotonicity and bounds for fixed dynamics;
* ``"projection"`` — recursive least squares on the over-parameterized
  linear-in-parameters form :math:`c_{jl}=b_jd_l`, followed by the
  projection of the estimate onto the bilinear consistency constraints
  :math:`c_{jl}c_{0r}=c_{0l}c_{jr}` (linearized at the estimate) using the
  RLS covariance.
"""

from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin

from .._qp import solve_qp
from ..identify.consequents import LinearConstraints, recursive_least_squares
from ..membership import Partition
from .arx import ARXModel
from .base import DynamicModel

__all__ = ["FuzzyHammerstein"]


class FuzzyHammerstein(DynamicModel, RegressorMixin, BaseEstimator):
    """Fuzzy Hammerstein model with a Ruspini input partition.

    Parameters
    ----------
    cores : array_like
        Cores of the triangular input sets (the knots of :math:`f`).
    na, nb, nk : int
        Orders and dead time of the linear part.
    method : {"alternating", "projection"}
    monotone : {"increasing", "decreasing", None}
        Monotonicity of the static characteristic (prior knowledge).
    d_bounds : (low, high), optional
        Bounds on the steady-state outputs :math:`d_l`.
    n_iter, tol : int, float
        Maximum iterations of the alternating algorithm and the stopping
        tolerance on the change of the mean squared error (the alternation
        converges slowly along the scaling direction of :math:`b_j d_l`).

    Attributes
    ----------
    a_, b_ : arrays
        Linear dynamics (unit static gain).
    d_ : array
        Steady-state outputs at the cores.

    Examples
    --------
    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> u = rng.uniform(1, 2, 600); v = 3*u**2 - 5*u + 6; y = np.full(600, 5.0)
    >>> for k in range(1, 600): y[k] = 0.9*y[k-1] + 0.1*v[k-1]
    >>> fh = FuzzyHammerstein(cores=np.linspace(1, 2, 11), na=1, nb=1).fit(u, y)
    >>> round(float(fh.a_[0]), 2), np.round(fh.static(np.array([1.0, 1.5, 2.0])), 1).tolist()
    (0.9, [4.0, 5.2, 8.0])
    """

    def __init__(self, cores=None, na=1, nb=1, nk=1, method="alternating", monotone="increasing",
                 d_bounds=None, n_iter=300, tol=1e-12, forgetting=1.0):
        self.cores = cores
        self.na = na
        self.nb = nb
        self.nk = nk
        self.method = method
        self.monotone = monotone
        self.d_bounds = d_bounds
        self.n_iter = n_iter
        self.tol = tol
        self.forgetting = forgetting

    # ------------------------------------------------------------- helpers
    def _mu(self, u):
        return self.partition_.membership(np.asarray(u, float).ravel())

    def _lagged(self, u, y):
        u = np.asarray(u, float).ravel()
        y = np.asarray(y, float).ravel()
        lag = max(self.na, self.nk + self.nb - 1)
        T = len(y)
        Ylag = np.column_stack([y[lag - i:T - i] for i in range(1, self.na + 1)]) if self.na else np.zeros((T - lag, 0))
        Mu = self._mu(u)
        Mlag = [Mu[lag - j:T - j] for j in range(self.nk, self.nk + self.nb)]
        return Ylag, Mlag, y[lag:], lag

    def _d_constraints(self):
        L = len(self.partition_)
        rows, rhs = [], []
        if self.monotone in ("increasing", "decreasing"):
            s = 1.0 if self.monotone == "increasing" else -1.0
            for l in range(L - 1):
                r = np.zeros(L)
                r[l], r[l + 1] = s, -s
                rows.append(r)
                rhs.append(0.0)
        lb = ub = None
        if self.d_bounds is not None:
            lb = np.full(L, self.d_bounds[0], float)
            ub = np.full(L, self.d_bounds[1], float)
        return LinearConstraints(np.array(rows) if rows else np.zeros((0, L)), np.array(rhs), lb=lb, ub=ub)

    # ---------------------------------------------------------------- fit
    def fit(self, u, y):
        u = np.asarray(u, float).ravel()
        y = np.asarray(y, float).ravel()
        cores = np.linspace(u.min(), u.max(), 6) if self.cores is None else np.asarray(self.cores, float)
        self.partition_ = Partition.ruspini(cores, name="u")
        if self.method == "alternating":
            self._fit_alternating(u, y)
        elif self.method == "projection":
            self._fit_projection(u, y)
        else:
            raise ValueError(f"unknown method {self.method!r}")
        self.interpretation_ = "local"
        self.lag_ = max(self.na, self.nk + self.nb - 1)
        return self

    def _fit_alternating(self, u, y):
        Ylag, Mlag, t, _ = self._lagged(u, y)
        L = len(self.partition_)
        d = np.interp(self.partition_.cores, np.sort(u), np.sort(y)) if self.monotone == "increasing" \
            else np.full(L, y.mean())
        cons_d = self._d_constraints()
        self.history_ = []
        for _ in range(self.n_iter):
            V = np.column_stack([M @ d for M in Mlag])
            X = np.column_stack([Ylag, V])
            # linear part: unconstrained LS, stability of the AR part is checked afterwards
            ab = np.linalg.lstsq(X, t, rcond=None)[0]
            a, b = ab[:self.na], ab[self.na:]
            # static part: QP in d for fixed dynamics
            Xd = sum(bj * M for bj, M in zip(b, Mlag))
            td = t - (Ylag @ a if self.na else 0.0)
            H = 2 * (Xd.T @ Xd + 1e-10 * np.eye(L))
            res = solve_qp(H, -2 * Xd.T @ td, cons_d.A if cons_d.A.size else None,
                           cons_d.b if cons_d.A.size else None, lb=cons_d.lb, ub=cons_d.ub)
            d = res.checked("estimation of the static part")
            self.history_.append(float(np.mean((td - Xd @ d) ** 2)))
            if len(self.history_) > 1 and (abs(self.history_[-2] - self.history_[-1])
                                           <= self.tol * max(self.history_[-1], 1e-300)):
                break
        self._set(a, b, d)

    def _fit_projection(self, u, y):
        Ylag, Mlag, t, _ = self._lagged(u, y)
        L = len(self.partition_)
        X = np.column_stack([Ylag] + Mlag)
        theta, P = recursive_least_squares(X, t, self.forgetting)
        na, nb = self.na, self.nb
        C = theta[na:].reshape(nb, L)                       # c_jl = b_j d_l
        ref = int(np.argmax(np.abs(C[0])))
        if nb > 1:
            # minimum-P^{-1}-distance projection onto the bilinear manifold
            # c_jl c_0,ref - c_0l c_j,ref = 0 (Gauss-Newton on the linearized constraints)
            th_hat, th = theta.copy(), theta.copy()
            pairs = [(j, l) for j in range(1, nb) for l in range(L) if l != ref]
            for _ in range(50):
                Cc = th[na:].reshape(nb, L)
                G = np.zeros((len(pairs), th.size))
                g = np.zeros(len(pairs))
                for k, (j, l) in enumerate(pairs):
                    g[k] = Cc[j, l] * Cc[0, ref] - Cc[0, l] * Cc[j, ref]
                    G[k, na + j * L + l] += Cc[0, ref]
                    G[k, na + ref] += Cc[j, l]
                    G[k, na + l] -= Cc[j, ref]
                    G[k, na + j * L + ref] -= Cc[0, l]
                rhs = G @ th - g
                th_new = th_hat - P @ G.T @ np.linalg.solve(G @ P @ G.T, G @ th_hat - rhs)
                if np.max(np.abs(th_new - th)) < 1e-12:
                    th = th_new
                    break
                th = th_new
            theta = th
            self.constraint_residual_ = float(np.max(np.abs(g))) if len(g) else 0.0
        a = theta[:na]
        C = theta[na:].reshape(nb, L)
        ratio = C[:, ref] / C[0, ref]
        bsum = 1.0 - a.sum()
        b = bsum * ratio / ratio.sum()
        d = C[0] / b[0]
        self.covariance_ = P
        self._set(a, b, d)

    def _set(self, a, b, d):
        a = np.asarray(a, float)
        b = np.asarray(b, float)
        d = np.asarray(d, float)
        g = b.sum() / (1.0 - a.sum())                       # normalize to unit static gain
        self.a_, self.b_, self.d_ = a, b / g, d * g

    # ------------------------------------------------------------ predict
    def static(self, u):
        """Static characteristic :math:`f(u)` (the steady-state output)."""
        return self._mu(u) @ self.d_

    def static_gain(self, u):
        """Slope :math:`f'(u)` of the static characteristic."""
        dmu = self.partition_.membership_derivative(np.atleast_1d(u))
        return dmu @ self.d_

    def inverse_static(self, v):
        """Input that gives the (intermediate) value ``v``; exact for monotone :math:`f`."""
        c = self.partition_.cores
        d = self.d_
        v = np.atleast_1d(np.asarray(v, float))
        if np.all(np.diff(d) > 0):
            return np.interp(v, d, c)
        if np.all(np.diff(d) < 0):
            return np.interp(v, d[::-1], c[::-1])
        grid = np.linspace(c[0], c[-1], 2001)
        f = self.static(grid)
        return np.array([grid[np.argmin(np.abs(f - vi))] for vi in v])

    def linear_part(self) -> ARXModel:
        """The linear dynamics :math:`v\\to y` as an :class:`~fuzzymbc.dynamic.ARXModel` (unit gain)."""
        return ARXModel(self.a_, self.b_, 0.0, self.nk)

    def local_arx(self, u_op) -> ARXModel:
        """Local linearization :math:`u\\to y` at the input ``u_op``: :math:`b_j f'(u_{op})`."""
        k = float(self.static_gain(u_op)[0])
        v0 = float(self.static(u_op)[0])
        c = self.b_.sum() * (v0 - k * float(u_op))
        return ARXModel(self.a_, self.b_ * k, c, self.nk)

    def local_model(self, y_hist, u_hist, u_op, H: int, method: str = "taylor", d=None):
        """Step response and local ARX model at the input ``u_op`` (see :class:`DynamicModel`)."""
        arx = self.local_arx(float(np.ravel(u_op)[0]))
        return arx.step_response(H), arx

    def simulate(self, u, y_init):
        u = np.asarray(u, float).ravel()
        v = self.static(u)
        y = np.zeros(len(u))
        y0 = np.atleast_1d(y_init)
        lag = max(self.na, self.nk + self.nb - 1)
        y[:min(lag, len(y0))] = y0[:lag]
        if len(y0) < lag:
            y[len(y0):lag] = y0[-1]
        for k in range(lag, len(u)):
            y[k] = sum(self.a_[i] * y[k - 1 - i] for i in range(self.na)) + \
                sum(self.b_[j] * v[k - self.nk - j] for j in range(self.nb))
        return y

    def predict(self, u, y):
        """One-step-ahead prediction."""
        Ylag, Mlag, _, lag = self._lagged(u, y)
        y = np.asarray(y, float).ravel()
        out = y.copy()
        out[lag:] = (Ylag @ self.a_ if self.na else 0.0) + sum(bj * M @ self.d_ for bj, M in zip(self.b_, Mlag))
        return out

    def forecast(self, y_hist, u_hist, u_future):
        r"""Prediction of :math:`y(k+1),\dots,y(k+H)` from past outputs/inputs (time order, ``u_hist[-1]`` = u(k-1))."""
        y = list(np.ravel(y_hist)[::-1])
        v = list(self.static(np.ravel(u_hist))[::-1])
        out = []
        for uj in np.ravel(u_future):
            v.insert(0, float(self.static(uj)[0]))                 # v[0] = v(k+j)
            yk = sum(self.a_[i] * y[i] for i in range(self.na)) + \
                sum(self.b_[j] * v[self.nk - 1 + j] for j in range(self.nb))
            y.insert(0, yk)
            out.append(yk)
        return np.array(out)[:, None]

    def steady_state(self, us):
        return float(self.static(us)[0])
