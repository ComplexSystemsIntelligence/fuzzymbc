# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Model predictive control with fuzzy models (book Sections 5.3–5.5, 5.7).

All predictive controllers minimize the generalized predictive control (GPC)
cost

.. math::
    J=\sum_{j=H_{p1}}^{H_{p2}}\|\mathbf w(k+j)-\hat{\mathbf y}(k+j)\|^2_{\mathbf Q}
    +\sum_{j=0}^{H_c-1}\|\Delta\mathbf u(k+j)\|^2_{\boldsymbol\Lambda}

subject to bounds on :math:`\mathbf u`, :math:`\Delta\mathbf u` and
:math:`\hat{\mathbf y}`, over the moves
:math:`\Delta\mathbf u(k),\dots,\Delta\mathbf u(k+H_c-1)` (the input is held
afterwards). The prediction is split into a free and a forced response,
:math:`\hat{\mathbf y}=\mathbf p+\boldsymbol\Theta\Delta\mathbf U`
(book eq. 5.18), which turns every step into a quadratic program.

:class:`FuzzyMPC` exposes the four design decisions the book analyzes in
Example 5.3 (16 configurations):

* ``linearization``: the local linear model of the forced response is obtained
  by the LPV interpretation (``"lpv"``) or by Taylor expansion (``"taylor"``);
* ``free_response``: computed with the nonlinear fuzzy model (``"nonlinear"``)
  or with the extracted linear model (``"linear"``);
* ``imc``: filtered model error modifies the set point (IMC scheme) or not;
* the identification method of the model (local/global) is a property of the
  model itself (``model.interpretation_``).

``strategy="nmpc"`` solves the full nonlinear problem by Gauss–Newton
sequential quadratic programming on the fuzzy model's own multi-step
prediction (successive linearization along the predicted trajectory).
"""

from __future__ import annotations

import numpy as np

from .._qp import solve_qp
from .base import Controller, History

__all__ = ["dynamic_matrix", "solve_gpc_qp", "disturbance_response", "FuzzyMPC", "LinearMPC", "DMC"]


def dynamic_matrix(S, hp1: int, hp2: int, hc: int):
    r"""Block dynamic matrix :math:`\boldsymbol\Theta` from step-response coefficients.

    ``S[j-1]`` is the :math:`(q\times m)` response of :math:`\mathbf y(k+j)`
    to a unit step of :math:`\mathbf u` applied at :math:`k`. Rows
    :math:`j=H_{p1},\dots,H_{p2}`, columns :math:`\Delta\mathbf u(k+l)`,
    :math:`l=0,\dots,H_c-1`.
    """
    S = np.asarray(S, float)
    if S.ndim == 1:
        S = S[:, None, None]
    q, m = S.shape[1], S.shape[2]
    Th = np.zeros(((hp2 - hp1 + 1) * q, hc * m))
    for r, j in enumerate(range(hp1, hp2 + 1)):
        for l in range(hc):
            if j - l >= 1:
                Th[r * q:(r + 1) * q, l * m:(l + 1) * m] = S[j - l - 1]
    return Th


def _cum(hc, m):
    return np.kron(np.tril(np.ones((hc, hc))), np.eye(m))


def solve_gpc_qp(Theta, p, w, Qdiag, Ldiag, u_prev, hc, u_min=None, u_max=None, du_max=None,
                 y_min=None, y_max=None, x0=None):
    r"""Solve one GPC step.

    :math:`\min\|\boldsymbol\Theta\Delta\mathbf U+\mathbf p-\mathbf w\|^2_Q+\|\Delta\mathbf U\|^2_\Lambda`.

    Returns the move sequence :math:`\Delta\mathbf U` (``hc * m``) and a status string.
    """
    m = np.size(u_prev)
    Qd = np.asarray(Qdiag, float)
    H = 2 * (Theta.T @ (Qd[:, None] * Theta) + np.diag(Ldiag))
    f = 2 * Theta.T @ (Qd * (p - w))
    A, b = [], []
    lb = ub = None
    Lc = _cum(hc, m)
    up = np.tile(np.atleast_1d(u_prev), hc)
    if u_max is not None:
        A.append(Lc)
        b.append(np.tile(u_max, hc) - up)
    if u_min is not None:
        A.append(-Lc)
        b.append(up - np.tile(u_min, hc))
    if du_max is not None:
        ub = np.tile(du_max, hc)
        lb = -ub
    unconstrained = not A and ub is None
    yA, yb = [], []
    if y_max is not None:
        yA.append(Theta)
        yb.append(np.resize(y_max, len(p)) - p)
    if y_min is not None:
        yA.append(-Theta)
        yb.append(p - np.resize(y_min, len(p)))
    if unconstrained and not yA:
        dU = np.linalg.solve(H, -f)
        return dU, "unconstrained"
    res = solve_qp(H, f, np.vstack(A + yA) if (A or yA) else None, np.concatenate(b + yb) if (b or yb) else None,
                   lb=lb, ub=ub, x0=x0)
    if res.success:
        return res.x, res.status
    status = "infeasible"
    if yA:   # output constraints cannot be met: keep only the input constraints
        res = solve_qp(H, f, np.vstack(A) if A else None, np.concatenate(b) if b else None, lb=lb, ub=ub)
        if res.success:
            return res.x, "output constraints relaxed"
    # no input sequence satisfies the input constraints (e.g. the previous input lies outside
    # the bounds by more than the rate limit allows): never use the solver output, apply the
    # safest admissible move instead and report it
    du = _safe_move(np.atleast_1d(u_prev), u_min, u_max, du_max)
    dU = np.zeros(hc * m)
    dU[:m] = du
    return dU, status + ": safe move"


def _safe_move(u_prev, u_min, u_max, du_max):
    """Move that keeps the input admissible, used when the QP has no feasible solution.

    The input is held where possible. If the rate limit and the bounds are incompatible,
    the bounds (physical limits) take priority and the input moves to the nearest bound.
    """
    lo = np.full(u_prev.shape, -np.inf) if u_min is None else np.broadcast_to(u_min, u_prev.shape)
    hi = np.full(u_prev.shape, np.inf) if u_max is None else np.broadcast_to(u_max, u_prev.shape)
    if du_max is not None:
        dmax = np.broadcast_to(du_max, u_prev.shape)
        rlo, rhi = np.maximum(lo, u_prev - dmax), np.minimum(hi, u_prev + dmax)
        ok = rlo <= rhi
        target = np.where(ok, np.clip(u_prev, rlo, rhi), np.clip(u_prev, lo, hi))
    else:
        target = np.clip(u_prev, lo, hi)
    return target - u_prev


class _MPCBase(Controller):
    def __init__(self, hp1=1, hp2=10, hc=2, Q=1.0, lam=0.1, u_min=None, u_max=None, du_max=None,
                 y_min=None, y_max=None, imc=True, filter_coef=0.0, disturbance="output"):
        self.hp1, self.hp2, self.hc = hp1, hp2, hc
        if disturbance not in ("output", "equation"):
            raise ValueError("disturbance must be 'output' or 'equation'")
        self.disturbance = disturbance
        self.Q, self.lam = Q, lam
        self.u_min, self.u_max, self.du_max = u_min, u_max, du_max
        self.y_min, self.y_max = y_min, y_max
        self.imc, self.filter_coef = imc, filter_coef
        self.preview = hp2 + 1

    def _weights(self, q, m):
        nH = self.hp2 - self.hp1 + 1
        Qd = np.tile(np.broadcast_to(np.atleast_1d(self.Q), (q,)), nH).astype(float)
        Ld = np.tile(np.broadcast_to(np.atleast_1d(self.lam), (m,)), self.hc).astype(float)
        return Qd, Ld

    def _reference(self, r, q):
        R = np.atleast_2d(np.asarray(r, float))
        if R.shape[1] != q:
            R = R.reshape(-1, q)
        idx = np.minimum(np.arange(self.hp1, self.hp2 + 1), len(R) - 1)
        return R[idx]

    def _bounds(self, m):
        def b(v):
            return None if v is None else np.broadcast_to(np.atleast_1d(v), (m,)).astype(float)
        return b(self.u_min), b(self.u_max), b(self.du_max)

    def _update_error(self, y):
        """Filtered model error e(k) = y(k) - yhat(k|k-1) (IMC / disturbance estimate)."""
        if self._last_pred is None or not self.imc:
            return
        e = np.atleast_1d(y) - self._last_pred
        a = self.filter_coef
        self.e_f = a * self.e_f + (1 - a) * e


class FuzzyMPC(_MPCBase):
    r"""Predictive controller for fuzzy (and other nonlinear) dynamic models.

    Parameters
    ----------
    model : FuzzyNARX, HFCM, FuzzyHammerstein or any model with ``forecast``
    hp1, hp2, hc : int
        Minimum and maximum prediction horizon and control horizon.
    Q : float or (q,) array
        Output weights. ``lam``: move suppression weights (per input).
    linearization : {"lpv", "taylor"}
    free_response : {"nonlinear", "linear"}
    strategy : {"linearized", "nmpc"}
        ``"linearized"``: one linearization per sample (instantaneous
        linearization, book Section 5.4); ``"nmpc"``: Gauss–Newton SQP on the
        nonlinear multi-step prediction (successive linearization along the
        predicted trajectory).
    imc : bool
        Model-error compensation with the filtered one-step prediction error
        (the IMC scheme of the book).
    disturbance : {"output", "equation"}
        How the model error enters the prediction. ``"output"`` (default, the
        book and DMC): a constant offset of the predicted outputs.
        ``"equation"``: a constant equation error whose response through the
        local autoregressive dynamics is added (:func:`disturbance_response`),
        which removes the steady-state offset left by a one-step-ahead error
        for slow, well-damped processes; near-integrating processes amplify it.
    filter_coef : float in [0, 1)
        Coefficient of the first-order error filter :math:`K_f`.
    u_min, u_max, du_max, y_min, y_max : array_like, optional
        Constraints.
    max_iter, tol : int, float
        Iterations of the NMPC solver.
    record : bool, default=False
        Keep, for every sample, the reference trajectory, the free response,
        the optimal predicted output and the planned inputs over the horizon
        in ``info["predictions"]`` (for analysis and plots).
    """

    name = "fuzzy MPC"

    def __init__(self, model, hp1=1, hp2=10, hc=2, Q=1.0, lam=0.1, linearization="lpv",
                 free_response="nonlinear", strategy="linearized", imc=True, filter_coef=0.0,
                 u_min=None, u_max=None, du_max=None, y_min=None, y_max=None, max_iter=20, tol=1e-6,
                 fd_step=1e-4, disturbance="output", record=False):
        super().__init__(hp1, hp2, hc, Q, lam, u_min, u_max, du_max, y_min, y_max, imc, filter_coef,
                         disturbance)
        self.record = record
        self.model = model
        self.linearization = linearization
        self.free_response = free_response
        self.strategy = strategy
        self.max_iter, self.tol, self.fd_step = max_iter, tol, fd_step

    # ------------------------------------------------------------ model API
    def _dims(self):
        m = self.model
        q = getattr(m, "n_outputs_", 1)
        nu = getattr(m, "n_inputs_", 1)
        return q, nu

    def _hist_len(self):
        m = self.model
        return max(getattr(m, "lag_", 2), getattr(m, "n_irm", 0), getattr(m, "na", 1) + getattr(m, "nb", 1)
                   + getattr(m, "nk", 1)) + 2

    def _forecast(self, Uf, d=None):
        m = self.model
        Yh, Uh = self.hist.Y, self.hist.U
        if d is not None and _accepts(m.forecast, "d"):
            out = m.forecast(Yh, Uh, Uf, d=d)
        else:
            out = m.forecast(Yh, Uh, Uf)
        return np.asarray(out, float).reshape(len(Uf), -1)

    def _local(self, u_prev, H, d=None):
        """Local linear model at the current operating point: step response ``(H, q, m)`` and local ARX.

        Every dynamic model of the package implements ``local_model``
        (:class:`fuzzymbc.dynamic.DynamicModel`); for other models the step
        response is obtained by differentiating ``forecast`` numerically.
        """
        m = self.model
        if hasattr(m, "local_model"):
            kw = {"method": self.linearization}
            if d is not None:
                kw["d"] = d
            return m.local_model(self.hist.Y, self.hist.U, u_prev, H, **kw)
        q, nu = self._dims()
        base = self._forecast(np.tile(u_prev, (H, 1)), d)
        S = np.zeros((H, q, nu))
        for j in range(nu):
            du = np.zeros(nu)
            du[j] = self.fd_step
            S[:, :, j] = (self._forecast(np.tile(u_prev + du, (H, 1)), d) - base) / self.fd_step
        return S, None

    # ------------------------------------------------------------- control
    def reset(self, y0=None, u0=None):
        q, nu = self._dims()
        y0 = np.zeros(q) if y0 is None else np.atleast_1d(y0)
        u0 = np.zeros(nu) if u0 is None else np.atleast_1d(u0)
        self.hist = History(self._hist_len(), y0, u0)
        self.u = u0.astype(float).copy()
        self.e_f = np.zeros(q)
        self._last_pred = None
        self._dU = None
        self.info = {"status": [], "iterations": [], "predictions": []}
        return self

    def step(self, r, y, d=None):
        q, nu = self._dims()
        y = np.atleast_1d(np.asarray(y, float))
        self._update_error(y)
        self.hist.push_y(y)
        H = self.hp2
        W = self._reference(r, q)
        Qd, Ld = self._weights(q, nu)
        u_min, u_max, du_max = self._bounds(nu)
        u_prev = self.u.copy()
        S, arx = self._local(u_prev, H, d)
        # model-error compensation: the filtered one-step error acts as a constant equation error
        self._corr = np.zeros((H, q))
        if self.imc and self.disturbance == "output":
            self._corr = np.tile(self.e_f, (H, 1))
        elif self.imc:
            Dr = disturbance_response(arx.A, H) if arx is not None and arx.na else np.tile(np.eye(q), (H, 1, 1))
            self._corr = np.einsum("hij,j->hi", Dr, self.e_f)
        P_free = None
        if self.strategy == "nmpc":
            dU, status, it = self._solve_nmpc(W, Qd, Ld, u_prev, u_min, u_max, du_max, d)
        else:
            if self.free_response == "linear" and arx is not None:
                P = _arx_free(arx, self.hist, u_prev, H)
            else:
                P = self._forecast(np.tile(u_prev, (H, 1)), d)
            P = P + self._corr
            Theta = dynamic_matrix(S, self.hp1, H, self.hc)
            p = P[self.hp1 - 1:H].ravel()
            dU, status = solve_gpc_qp(Theta, p, W.ravel(), Qd, Ld, u_prev, self.hc, u_min, u_max, du_max,
                                      self.y_min, self.y_max)
            it = 1
            P_free = P
        if self.record:
            U_plan = self._inputs(u_prev, dU, nu)
            Y_plan = self._forecast(U_plan, d) + self._corr
            self.info["predictions"].append({"reference": W, "free": P_free, "predicted": Y_plan,
                                             "inputs": U_plan, "hp1": self.hp1})
        self.u = u_prev + dU[:nu]
        self.info["status"].append(status)
        self.info["iterations"].append(it)
        # one-step prediction yhat(k+1|k) for the model-error estimate of the next sample
        self._last_pred = self._forecast(self.u[None], d)[0] if self.imc else None
        self.hist.push_u(self.u)
        return self.u.copy()

    def _inputs(self, u_prev, dU, nu):
        U = u_prev + np.cumsum(dU.reshape(self.hc, nu), axis=0)
        return np.vstack([U, np.tile(U[-1], (self.hp2 - self.hc, 1))])

    def _solve_nmpc(self, W, Qd, Ld, u_prev, u_min, u_max, du_max, d):
        q, nu = self._dims()
        n = self.hc * nu
        dU = np.zeros(n) if self._dU is None else np.r_[self._dU[nu:], np.zeros(nu)]
        w = W.ravel()

        def outputs(dU_):
            Y = self._forecast(self._inputs(u_prev, dU_, nu), d) + self._corr
            return Y[self.hp1 - 1:self.hp2].ravel()

        def cost(dU_, Y_):
            e = Y_ - w
            return float(e @ (Qd * e) + dU_ @ (Ld * dU_))

        def violation(Y_):
            v = 0.0
            if self.y_max is not None:
                v += float(np.sum(np.maximum(Y_ - np.resize(self.y_max, len(Y_)), 0.0)))
            if self.y_min is not None:
                v += float(np.sum(np.maximum(np.resize(self.y_min, len(Y_)) - Y_, 0.0)))
            return v

        Y = outputs(dU)
        J = cost(dU, Y)
        V = violation(Y)
        it = 0
        status = "nmpc"
        for it in range(1, self.max_iter + 1):  # noqa: B007  (the iteration count is reported)
            Th = np.zeros((len(Y), n))
            for j in range(n):
                e = np.zeros(n)
                e[j] = self.fd_step
                Th[:, j] = (outputs(dU + e) - Y) / self.fd_step
            # QP in the full move vector, linearized around the current iterate
            p_lin = Y - Th @ dU
            dU_new, status = solve_gpc_qp(Th, p_lin, w, Qd, Ld, u_prev, self.hc, u_min, u_max, du_max,
                                          self.y_min, self.y_max, x0=dU)
            if status.startswith("infeasible"):
                dU = dU_new          # safe move; the nonlinear iteration cannot continue
                break
            step = dU_new - dU
            t = 1.0
            while t > 1e-3:      # backtracking line search: feasibility first, then the true cost
                cand = dU + t * step
                Yc = outputs(cand)
                Jc, Vc = cost(cand, Yc), violation(Yc)
                if Vc < V - 1e-12 or (Vc <= V + 1e-12 and Jc <= J + 1e-12):
                    break
                t *= 0.5
            if t <= 1e-3:
                break
            dU, Y, J, V = cand, Yc, Jc, Vc
            if np.max(np.abs(t * step)) < self.tol:
                break
        self._dU = dU
        if V > 1e-9 and not status.startswith("infeasible"):
            status = "nmpc: output constraints violated"
        return dU, status, it


def disturbance_response(A, H):
    r"""Response of :math:`\mathbf y(k+1..k+H)` to a constant unit equation error, ``(H, q, q)``.

    For an ARX model :math:`\mathbf y(k)=\sum_i\mathbf A_i\mathbf y(k-i)+\dots+\mathbf d` a constant
    one-step error :math:`\mathbf d` accumulates through the autoregressive part; adding its
    response to the free response makes the predictive controller offset-free (the role of the
    integrated noise model of GPC).
    """
    A = np.asarray(A, float)
    na, q = A.shape[0], A.shape[1]
    Y = np.zeros((H + na, q, q))
    for j in range(na, H + na):
        Y[j] = np.eye(q) + sum(A[i] @ Y[j - 1 - i] for i in range(na))
    return Y[na:]


def _accepts(fn, name):
    import inspect

    try:
        return name in inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return False


def _arx_free(arx, hist, u_prev, H):
    """Free response of a local affine ARX model with the input held at ``u_prev``."""
    F, G, Hm, f = arx.to_ss()
    x = arx.state(hist.Y[::-1], hist.U[::-1])
    out = []
    for _ in range(H):
        x = F @ x + G @ u_prev + f
        out.append(Hm @ x)
    return np.array(out)


class LinearMPC(FuzzyMPC):
    """GPC/MPC with a fixed linear (affine) ARX model — the linear benchmark of the case studies."""

    name = "linear MPC"

    def __init__(self, arx, n_outputs=None, n_inputs=None, **kw):
        self.arx = arx
        super().__init__(_ARXPredictor(arx), free_response="linear", **kw)

    def _local(self, u_prev, H, d=None):
        return self.arx.step_response(H), self.arx


class _ARXPredictor:
    def __init__(self, arx):
        self.arx = arx
        self.n_outputs_, self.n_inputs_ = arx.n_outputs, arx.n_inputs
        self.lag_ = max(arx.na, arx.nk + arx.nb - 1)

    def forecast(self, Yh, Uh, Uf):
        F, G, Hm, f = self.arx.to_ss()
        x = self.arx.state(np.asarray(Yh)[::-1], np.asarray(Uh)[::-1])
        out = []
        for u in np.asarray(Uf).reshape(len(Uf), -1):
            x = F @ x + G @ u + f
            out.append(Hm @ x)
        return np.array(out)


class DMC(_MPCBase):
    r"""Dynamic matrix control with a fixed step-response model (SISO or MIMO).

    The free response is the classical DMC one: the effect of past moves on
    the step-response model plus the current model error.
    """

    name = "DMC"

    def __init__(self, step_response, n_model=None, **kw):
        super().__init__(**kw)
        S = np.asarray(step_response, float)
        self.S = S[:, None, None] if S.ndim == 1 else S
        self.N = len(self.S) if n_model is None else n_model

    def reset(self, y0=None, u0=None):
        q, m = self.S.shape[1], self.S.shape[2]
        self.u = np.zeros(m) if u0 is None else np.atleast_1d(u0).astype(float)
        self.past_du = np.zeros((self.N, m))   # newest first
        self.y_model = np.zeros(q) if y0 is None else np.atleast_1d(y0).astype(float)
        self.y0 = self.y_model.copy()
        self.info = {"status": []}
        return self

    def _free(self, H):
        S = self.S
        N = self.N
        q = S.shape[1]
        out = np.zeros((H, q))
        Sx = np.concatenate([S, np.repeat(S[-1:], H + N, axis=0)])
        for j in range(1, H + 1):
            for i in range(N):
                # move made i+1 samples ago contributes S_{j+i+1} - S_{i+1}
                out[j - 1] += (Sx[j + i] - Sx[i]) @ self.past_du[i]
        return out

    def step(self, r, y, d=None):
        q, m = self.S.shape[1], self.S.shape[2]
        y = np.atleast_1d(np.asarray(y, float))
        H = self.hp2
        W = self._reference(r, q)
        P = y + self._free(H)
        Qd, Ld = self._weights(q, m)
        Theta = dynamic_matrix(self.S, self.hp1, H, self.hc)
        u_min, u_max, du_max = self._bounds(m)
        dU, status = solve_gpc_qp(Theta, P[self.hp1 - 1:H].ravel(), W.ravel(), Qd, Ld, self.u, self.hc,
                                  u_min, u_max, du_max, self.y_min, self.y_max)
        du = dU[:m]
        self.u = self.u + du
        self.past_du = np.vstack([du[None], self.past_du[:-1]])
        self.info["status"].append(status)
        return self.u.copy()
