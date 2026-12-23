# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Inverse-model, IMC, predictor–corrector, fuzzy-Hammerstein and adaptive controllers.

* :class:`InverseModelController` — inversion of a fuzzy NARX model in an
  internal model control (IMC) structure (book Section 5.2, Examples 5.1, 5.2);
* :class:`PredictorCorrector` — the HFCM-based predictor–corrector controller
  (PCC, book Section 5.6, Example 5.6);
* :class:`FuzzyHammersteinMPC` — GPC on the linear part of a fuzzy Hammerstein
  model with inversion of the static nonlinearity and iterative constraint
  mapping (book Section 5.8, Example 5.8);
* :class:`AdaptiveFuzzyMPC` — recursive, constrained (grey-box) adaptation
  of the rule consequents combined with fuzzy MPC (book Section 5.9).
"""

from __future__ import annotations

import numpy as np

from .._qp import QPError
from ..identify.consequents import (
    LinearConstraints,
    project_onto_constraints,
    regression_matrices,
    rls_trace_limit,
    rls_update,
)
from .base import Controller, History
from .mpc import FuzzyMPC, _MPCBase, disturbance_response, dynamic_matrix

__all__ = ["InverseModelController", "PredictorCorrector", "FuzzyHammersteinMPC", "AdaptiveFuzzyMPC"]


class InverseModelController(Controller):
    r"""Inverse fuzzy model based control in an IMC structure.

    For a NARX model :math:`y(k+1)=f(\dots,u(k),\dots)` (:math:`n_k=1`) the
    control signal solves :math:`f(\dots,u(k),\dots)=w_f(k)-e_f(k)`, where
    :math:`w_f` is the filtered reference and :math:`e_f` the filtered
    difference between the process output and the output of the internal
    model running in parallel with the process (book Fig. 5.4).

    Parameters
    ----------
    model : FuzzyNARX
        Fitted model; its static part must provide ``invert``.
    reference_filter, error_filter : float in [0, 1)
        First-order filter coefficients: ``x_f <- a * x_f + (1 - a) * x``
        (the book uses :math:`\alpha=0.4`, i.e. ``a = 0.6``).
    internal_model : {"parallel", "measured"}
        Regressors of the inverse: outputs of the parallel internal model
        (IMC) or the measured outputs (direct inverse control).
    u_min, u_max : float
    """

    name = "inverse IMC"

    def __init__(self, model, reference_filter=0.6, error_filter=0.6, internal_model="parallel",
                 u_min=-np.inf, u_max=np.inf):
        self.model = model
        self.reference_filter = reference_filter
        self.error_filter = error_filter
        self.internal_model = internal_model
        self.u_min, self.u_max = u_min, u_max

    def reset(self, y0=None, u0=None):
        n = self.model.lag_ + 2
        self.hist = History(n, y0, u0)          # measured
        self.mhist = History(n, y0, u0)         # internal model
        self.w_f = np.atleast_1d(y0).astype(float).copy()
        self.e_f = np.zeros_like(self.w_f)
        self.u = np.atleast_1d(u0).astype(float).copy()
        self.info = {"solved": []}
        return self

    def step(self, r, y, d=None):
        m = self.model
        y = np.atleast_1d(np.asarray(y, float))
        self.hist.push_y(y)
        # internal model output for time k (prediction made with u(k-1))
        ym = m.predict_next(self.mhist.Y[::-1], self.mhist.U[::-1])
        ym = np.atleast_1d(ym)
        self.mhist.push_y(ym)
        a, b = self.reference_filter, self.error_filter
        self.w_f = a * self.w_f + (1 - a) * np.atleast_1d(r)[:1]
        self.e_f = b * self.e_f + (1 - b) * (y - ym)
        target = float((self.w_f - self.e_f)[0])
        H = self.mhist if self.internal_model == "parallel" else self.hist
        y_past = H.Y[::-1]
        u_past = np.vstack([self.u[None], H.U[::-1]])     # u(k) placeholder at position 0
        phi = m.regressor(y_past, u_past)
        idx = m.na * m.n_outputs_            # position of u(k) (first input regressor, nk = 1)
        lo = max(self.u_min, float(m.u_min_[0]))
        hi = min(self.u_max, float(m.u_max_[0]))
        u, ok = m.model_.invert(target, phi, idx, bounds=(lo, hi), prefer=float(self.u[0]))
        self.info["solved"].append(ok)
        self.u = np.array([np.clip(u, self.u_min, self.u_max)])
        self.hist.push_u(self.u)
        self.mhist.push_u(self.u)
        return self.u.copy()


class PredictorCorrector(Controller):
    r"""HFCM-based predictor–corrector controller (PCC, book Section 5.6).

    The control rule requires :math:`\hat y(k+H_p)=w(k+H_p)` with the input
    held constant, using the series-parallel HFCM prediction with the
    reference point :math:`u_s=f_s^{-1}(y(k))`:

    .. math::
        u(k)=\frac{\big(w(k+H_p)-y(k)\big)/K_s(u_s)+u_s-\sum_{i=H_p+1}^{N}h_iu(k-i+H_p)}
        {\sum_{i=1}^{H_p}h_i}.

    The correction step is implicit: every prediction restarts from the
    measured output.
    """

    name = "PCC"

    def __init__(self, hfcm, hp: int = 5, u_min=-np.inf, u_max=np.inf, d_index=None):
        self.hfcm = hfcm
        self.hp = hp
        self.u_min, self.u_max = u_min, u_max
        self.preview = hp + 1

    def reset(self, y0=None, u0=None):
        self.u_hist = [float(np.ravel(u0)[0])] * self.hfcm.n_irm
        self.info = {}
        return self

    def step(self, r, y, d=None):
        m = self.hfcm
        R = np.ravel(r)
        w = R[min(self.hp, len(R) - 1)]
        yk = float(np.ravel(y)[0])
        h = m.weights(d)
        us = m.inverse_static(yk, d, prefer=self.u_hist[-1])
        K = m.steady_state_gain(us, d)
        past = np.array(self.u_hist[::-1])                 # u(k-1), u(k-2), ...
        # sum_{i=Hp+1}^{N} h_i u(k - i + Hp): i = Hp + 1 + j -> u(k - 1 - j)
        tail = h[self.hp:] @ past[:len(h) - self.hp]
        head = h[:self.hp].sum()
        u = ((w - yk) / K + us - tail) / head if abs(K) > 1e-12 else self.u_hist[-1]
        u = float(np.clip(u, self.u_min, self.u_max))
        self.u_hist = self.u_hist[1:] + [u]
        return np.array([u])


class FuzzyHammersteinMPC(_MPCBase):
    r"""GPC with a fuzzy Hammerstein model (book Section 5.8).

    The optimization runs on the intermediate variable :math:`v=f(u)` of the
    linear part, so it is a QP; the control signal is recovered by the
    (exact) inversion :math:`u=f^{-1}(v)`. Input bounds map to bounds on
    :math:`v` through the monotone :math:`f`; rate constraints are mapped
    iteratively — the bounds on :math:`v(k+l)` are recomputed from the
    previous solution until the input trajectory satisfies them (worst-case
    constraint refinement). The move suppression is
    :math:`\lambda=\lambda_0K(u)^2` (book eq. 5.60) when ``scale_lambda``.
    """

    name = "FH-MPC"

    def __init__(self, fh, hp1=1, hp2=10, hc=2, lam=0.1, u_min=None, u_max=None, du_max=None, imc=True,
                 filter_coef=0.0, scale_lambda=False, max_refine=10, disturbance="output"):
        super().__init__(hp1, hp2, hc, 1.0, lam, u_min, u_max, du_max, None, None, imc, filter_coef,
                         disturbance)
        self.fh = fh
        self.scale_lambda = scale_lambda
        self.max_refine = max_refine

    def reset(self, y0=None, u0=None):
        n = max(self.fh.na, self.fh.nk + self.fh.nb) + 2
        self.hist = History(n, y0, u0)
        self.u = np.atleast_1d(u0).astype(float).copy()
        self.e_f = np.zeros(1)
        self._last_pred = None
        self.info = {"refinements": []}
        return self

    def step(self, r, y, d=None):
        fh = self.fh
        y = np.atleast_1d(np.asarray(y, float))
        self._update_error(y)
        self.hist.push_y(y)
        H = self.hp2
        W = self._reference(r, 1)
        lin = fh.linear_part()
        S = lin.step_response(H)
        u_prev = float(self.u[0])
        v_prev = float(fh.static(u_prev)[0])
        # free response of the linear part with v held at v_prev
        P = fh.forecast(self.hist.Y, self.hist.U, np.full(H, u_prev))[:, 0]
        if self.imc and self.disturbance == "output":
            P = P + self.e_f[0]
        elif self.imc:                    # constant equation error through the linear dynamics
            P = P + disturbance_response(lin.A, H)[:, 0, 0] * self.e_f[0]
        Theta = dynamic_matrix(S, self.hp1, H, self.hc)
        p = P[self.hp1 - 1:H]
        lam = self.lam
        if self.scale_lambda:
            lam = lam * float(fh.static_gain(u_prev)[0]) ** 2
        Qd, Ld = self._weights(1, 1)
        Ld = np.full_like(Ld, lam)
        vlo = vhi = None
        if self.u_min is not None and self.u_max is not None:
            fa, fb = float(fh.static(self.u_min)[0]), float(fh.static(self.u_max)[0])
            vlo, vhi = min(fa, fb), max(fa, fb)
        dv_lo = np.full(self.hc, -np.inf)
        dv_hi = np.full(self.hc, np.inf)
        n_ref = 0
        for n_ref in range(self.max_refine + 1):
            dV = self._solve(Theta, p, W.ravel(), Qd, Ld, v_prev, vlo, vhi, dv_lo, dv_hi)
            V = v_prev + np.cumsum(dV)
            U = fh.inverse_static(V)
            if self.du_max is None:
                break
            Uall = np.r_[u_prev, U]
            dU = np.diff(Uall)
            if np.all(np.abs(dU) <= self.du_max + 1e-9):
                break
            # worst-case refinement: v(k+l) within the image of u(k+l-1) +/- du_max
            for l in range(self.hc):
                ua = Uall[l]
                fa = float(fh.static(ua - self.du_max)[0]) - (v_prev if l == 0 else V[l - 1])
                fb = float(fh.static(ua + self.du_max)[0]) - (v_prev if l == 0 else V[l - 1])
                dv_lo[l] = max(dv_lo[l], min(fa, fb)) if n_ref else min(fa, fb)
                dv_hi[l] = min(dv_hi[l], max(fa, fb)) if n_ref else max(fa, fb)
        self.info["refinements"].append(n_ref)
        u = float(np.clip(U[0], self.u_min if self.u_min is not None else -np.inf,
                          self.u_max if self.u_max is not None else np.inf))
        if self.du_max is not None:
            u = float(np.clip(u, u_prev - self.du_max, u_prev + self.du_max))
        self.u = np.array([u])
        self._last_pred = fh.forecast(self.hist.Y, self.hist.U, self.u)[0] if self.imc else None
        self.hist.push_u(self.u)
        return self.u.copy()

    def _solve(self, Theta, p, w, Qd, Ld, v_prev, vlo, vhi, dv_lo, dv_hi):
        from .._qp import solve_qp

        hc = self.hc
        Hm = 2 * (Theta.T @ (Qd[:, None] * Theta) + np.diag(Ld))
        f = 2 * Theta.T @ (Qd * (p - w))
        A, b = [], []
        Lc = np.tril(np.ones((hc, hc)))
        if vhi is not None:
            A += [Lc, -Lc]
            b += [np.full(hc, vhi - v_prev), np.full(hc, v_prev - vlo)]
        lb = np.where(np.isfinite(dv_lo), dv_lo, -np.inf)
        ub = np.where(np.isfinite(dv_hi), dv_hi, np.inf)
        if not A and not np.any(np.isfinite(lb)) and not np.any(np.isfinite(ub)):
            return np.linalg.solve(Hm, -f)
        res = solve_qp(Hm, f, np.vstack(A) if A else None, np.concatenate(b) if b else None,
                       lb=lb if np.any(np.isfinite(lb)) else None, ub=ub if np.any(np.isfinite(ub)) else None)
        if not res.success:
            # infeasible: hold the intermediate variable (the input clipping below keeps u admissible)
            self.info.setdefault("infeasible", []).append(len(self.info["refinements"]))
            return np.zeros(hc)
        return res.x


class AdaptiveFuzzyMPC(FuzzyMPC):
    r"""Fuzzy MPC with recursive, constrained adaptation of the rule consequents (book Section 5.9).

    After every sample the consequents of the TS model inside the
    :class:`~fuzzymbc.dynamic.FuzzyNARX` model are updated by recursive least
    squares with forgetting (global or local objective) and, when
    ``constraints`` are given, projected onto them with the RLS covariance
    (:func:`~fuzzymbc.identify.project_onto_constraints`), so that the
    adapted model keeps the prior knowledge (stability, gains, ...).

    Parameters
    ----------
    forgetting : float
        Forgetting factor :math:`\lambda\le1`.
    P0 : float
        Initial covariance scale.
    max_trace : float, "auto" or None
        The forgetting stops while the trace of the RLS covariance exceeds this limit, so the
        estimator does not wind up in steady operation. ``"auto"``: ten times the initial
        trace; ``None``: no protection.
    constraints : LinearConstraints, optional
    estimation : {"global", "local"}
    """

    name = "adaptive fuzzy MPC"

    def __init__(self, model, forgetting=0.99, P0=1.0, constraints: LinearConstraints | None = None,
                 estimation="global", max_trace="auto", **kw):
        super().__init__(model, **kw)
        self.forgetting, self.P0 = forgetting, P0
        self.max_trace = max_trace
        self.constraints = constraints
        self.estimation = estimation

    def reset(self, y0=None, u0=None):
        super().reset(y0, u0)
        ts = self.model.model_
        self.theta = ts.consequent_vector(0).copy()
        self.P = np.eye(self.theta.size) * self.P0
        self._trace_limit = rls_trace_limit(self.max_trace, self.P)
        self._phi = None
        self.info["theta"] = []
        return self

    def step(self, r, y, d=None):
        ts = self.model.model_
        if self._phi is not None:
            B = ts.firing_strengths(self._phi[None])
            Xe = ts._extend(self._phi[None])
            Phi, t = regression_matrices(B, Xe, np.atleast_1d(y)[:1], self.estimation)
            for phi, tk in zip(Phi, t):
                self.theta, self.P = rls_update(self.theta, self.P, phi, tk, self.forgetting, self._trace_limit)
            th = self.theta
            if self.constraints is not None and self.constraints.violation(th) > 1e-9:
                try:
                    th = project_onto_constraints(th, self.P, self.constraints)
                except QPError:
                    # an invalid estimate is never published: keep the last valid model
                    th = ts.theta_[:, :, 0].ravel().copy()
                    self.theta = th.copy()
                    self.info.setdefault("projection_failed", []).append(len(self.info["theta"]))
            ts.theta_[:, :, 0] = th.reshape(ts.theta_.shape[0], ts.theta_.shape[1])
            self.info["theta"].append(th.copy())
        u = super().step(r, y, d)
        # regressor that predicts y(k+1) with the applied u(k)
        m = self.model
        self._phi = m.regressor(self.hist.Y[::-1], self.hist.U[::-1])
        return u
