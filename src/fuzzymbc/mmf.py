# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Fuzzy models with multivariate membership functions (MMF; book Sections 2.3, 4.5).

The input space is partitioned into simplices by a Delaunay triangulation of
a set of nodes :math:`\mathbf{n}_1,\dots,\mathbf{n}_M`. Every node carries a
multivariate (pyramid-shaped) membership function: inside a simplex
:math:`s` with vertices :math:`\mathbf{n}_{s_0},\dots,\mathbf{n}_{s_n}` the
memberships are the barycentric coordinates

.. math::
    [\mu_{s_0}(\mathbf{x}),\dots,\mu_{s_n}(\mathbf{x})]=[\mathbf{x}^T\ 1]\,\mathbf{P}_s^{-1},\qquad
    \mathbf{P}_s=\begin{bmatrix}\mathbf{n}_{s_0}^T&1\\ \vdots&\vdots\\ \mathbf{n}_{s_n}^T&1\end{bmatrix},

and they sum to one. With singleton consequents :math:`p_v` at the nodes the
model :math:`\hat y=\sum_v\mu_v(\mathbf{x})p_v` is continuous and piecewise
affine: each simplex is an exact local linear model
:math:`\hat y=\mathbf{g}_s^T\mathbf{x}+h_s`,
:math:`[\mathbf{g}_s^T\ h_s]^T=\mathbf{P}_s^{-1}\mathbf{p}_s`. The local and
the global interpretation of the model therefore coincide, the inverse can
be computed exactly, and prior knowledge on gains, monotonicity and stability
is linear in the node values (Abonyi, Babuška & Szeifert, IEEE SMC-B 31
(2001) 755–767).

The step-wise rule construction algorithm (book Section 4.5.2) starts from a
coarse partition and inserts a new node at the error-weighted center of the
simplex with the largest squared error until the desired number of nodes is
reached; MSE and information criteria are recorded along the way.
"""

from __future__ import annotations

import numpy as np
from scipy.spatial import Delaunay
from sklearn.base import BaseEstimator, RegressorMixin

from ._qp import solve_qp
from .identify.consequents import LinearConstraints
from .ts import FuzzyModelMixin

__all__ = ["MMFModel", "gradient_constraints", "stability_gain_constraints"]


class MMFModel(FuzzyModelMixin, RegressorMixin, BaseEstimator):
    r"""Fuzzy model with multivariate (simplicial) membership functions.

    Parameters
    ----------
    n_nodes : int, default=20
        Number of nodes (rules) after the step-wise construction.
    nodes : (M0, n) array_like, optional
        Initial nodes. Default: the corners of the data box (and the edge
        midpoints in 2-D, as in the book's Box–Jenkins example).
    constraints : callable, optional
        ``constraints(model) -> LinearConstraints`` on the node values; it is
        evaluated for the current triangulation at every step, so constraints
        can depend on the simplices (see :func:`gradient_constraints`).
    criterion_penalty : {"bic", "aic"}, default="bic"
        Information criterion recorded in ``history_``.

    Attributes
    ----------
    nodes_ : (M, n) array
    values_ : (M,) array
        Node consequents :math:`p_v`.
    simplices_ : (S, n+1) int array
    history_ : dict
        ``n_nodes``, ``mse``, ``ic`` along the construction.
    interpretation_ : "local"

    Examples
    --------
    >>> import numpy as np
    >>> rng = np.random.default_rng(1)
    >>> X = rng.uniform(0, 1, (300, 2)); y = np.sin(3 * X[:, 0]) + X[:, 1]
    >>> m = MMFModel(n_nodes=25).fit(X, y)
    >>> m.nodes_.shape, float(np.sqrt(np.mean((m.predict(X) - y) ** 2))) < 0.05
    ((25, 2), True)
    """

    def __init__(self, n_nodes=20, nodes=None, constraints=None, criterion_penalty="bic", feature_names=None):
        self.n_nodes = n_nodes
        self.nodes = nodes
        self.constraints = constraints
        self.criterion_penalty = criterion_penalty
        self.feature_names = feature_names

    # --------------------------------------------------------------- geometry
    def _initial_nodes(self, X):
        lo, hi = X.min(axis=0), X.max(axis=0)
        n = X.shape[1]
        if self.nodes is not None:
            nodes = np.asarray(self.nodes, float)
            corners = np.array(np.meshgrid(*[[lo[j], hi[j]] for j in range(n)], indexing="ij")).reshape(n, -1).T
            missing = [c for c in corners if not np.any(np.all(np.isclose(nodes, c), axis=1))]
            return np.vstack([nodes] + ([np.array(missing)] if missing else []))
        if n == 2:
            mid = 0.5 * (lo + hi)
            return np.array([[lo[0], lo[1]], [hi[0], lo[1]], [lo[0], hi[1]], [hi[0], hi[1]],
                             [mid[0], lo[1]], [lo[0], mid[1]], [hi[0], mid[1]], [mid[0], hi[1]]])
        return np.array(np.meshgrid(*[[lo[j], hi[j]] for j in range(n)], indexing="ij")).reshape(n, -1).T

    def _triangulate(self):
        n = self.nodes_.shape[1]
        if n == 1:
            order = np.argsort(self.nodes_[:, 0])
            self.simplices_ = np.column_stack([order[:-1], order[1:]])
            self._tri = None
        else:
            Zn = (self.nodes_ - self.lo_) / self.span_
            self._tri = Delaunay(Zn)
            self.simplices_ = self._tri.simplices.copy()
        P = np.concatenate([self.nodes_[self.simplices_], np.ones(self.simplices_.shape + (1,))], axis=2)
        self.simplex_inverse_ = np.linalg.inv(P)        # (S, n+1, n+1)

    def find_simplex(self, X):
        """Index of the simplex containing each sample (inputs are clipped to the node box)."""
        X = np.clip(np.atleast_2d(np.asarray(X, float)), self.lo_, self.lo_ + self.span_)
        if self._tri is None:
            v = self.nodes_[self.simplices_, 0]
            s = np.searchsorted(v[:, 1], X[:, 0], side="left")
            return np.clip(s, 0, len(v) - 1)
        s = self._tri.find_simplex((X - self.lo_) / self.span_, tol=1e-9)
        bad = s < 0
        if bad.any():   # numerical edge cases: nearest simplex by barycentric distance
            T = self._tri.transform
            Zb = (X[bad] - self.lo_) / self.span_
            best = []
            for z in Zb:
                b = np.einsum("sij,sj->si", T[:, :-1], z - T[:, -1])
                bb = np.column_stack([b, 1 - b.sum(axis=1)])
                best.append(int(np.argmax(bb.min(axis=1))))
            s[bad] = best
        return s

    def memberships(self, X):
        r"""Node memberships :math:`\mu_v(\mathbf{x}_k)`, shape ``(N, M)`` (rows sum to one)."""
        X = np.clip(np.atleast_2d(np.asarray(X, float)), self.lo_, self.lo_ + self.span_)
        s = self.find_simplex(X)
        Xe = np.column_stack([X, np.ones(len(X))])
        w = np.einsum("nj,njv->nv", Xe, self.simplex_inverse_[s])
        W = np.zeros((len(X), len(self.nodes_)))
        np.put_along_axis(W, self.simplices_[s], w, axis=1)
        return W

    firing_strengths = memberships

    # ------------------------------------------------------------------ fit
    def _estimate(self, W, y):
        cons = self.constraints(self) if callable(self.constraints) else self.constraints
        if cons is None or cons.is_empty:
            return np.linalg.lstsq(W, y, rcond=None)[0]
        H = 2 * (W.T @ W + 1e-10 * np.eye(W.shape[1]))
        res = solve_qp(H, -2 * W.T @ y, cons.A if cons.A.size else None, cons.b if cons.A.size else None,
                       cons.Aeq if cons.Aeq.size else None, cons.beq if cons.Aeq.size else None, cons.lb, cons.ub)
        self.qp_info_ = res
        return res.checked("constrained MMF estimation")

    def fit(self, X, y):
        X = np.atleast_2d(np.asarray(X, float))
        y = np.asarray(y, float).ravel()
        self.n_features_in_ = X.shape[1]
        self.lo_, self.span_ = X.min(axis=0), np.ptp(X, axis=0)
        self.span_[self.span_ == 0] = 1.0
        self.input_min_, self.input_max_ = self.lo_, self.lo_ + self.span_
        self.nodes_ = self._initial_nodes(X)
        hist = {"n_nodes": [], "mse": [], "ic": []}
        N = len(y)
        while True:
            self._triangulate()
            W = self.memberships(X)
            self.values_ = self._estimate(W, y)
            err = (y - W @ self.values_) ** 2
            mse = float(err.mean())
            M = len(self.nodes_)
            pen = np.log(N) if self.criterion_penalty == "bic" else 2.0
            hist["n_nodes"].append(M)
            hist["mse"].append(mse)
            hist["ic"].append(float(N * np.log(max(mse, 1e-300)) + pen * M))
            if M >= self.n_nodes:
                break
            s = self.find_simplex(X)
            errS = np.bincount(s, weights=err, minlength=len(self.simplices_))
            new = None
            for worst in np.argsort(-errS):
                idx = s == worst
                if errS[worst] <= 0 or idx.sum() == 0:
                    break
                cand = (X[idx] * err[idx, None]).sum(axis=0) / errS[worst]
                if np.min(np.linalg.norm((self.nodes_ - cand) / self.span_, axis=1)) > 1e-3:
                    new = cand
                    break
            if new is None:
                break
            self.nodes_ = np.vstack([self.nodes_, new])
        self.history_ = {k: np.array(v) for k, v in hist.items()}
        self.n_rules_ = len(self.nodes_)
        self.n_outputs_ = 1
        self._single_output = True
        self.interpretation_ = "local"
        return self

    def refit(self, X, y):
        """Re-estimate the node values for the current nodes (e.g. with new constraints)."""
        self._triangulate()
        self.values_ = self._estimate(self.memberships(np.atleast_2d(X)), np.ravel(y))
        return self

    # -------------------------------------------------------------- predict
    def _predict2d(self, X):
        return (self.memberships(X) @ self.values_)[:, None]

    def predict(self, X):
        return self._predict2d(X)[:, 0]

    def local_parameters(self):
        r"""Local affine models of the simplices, ``(S, n+1)``: rows :math:`[\mathbf g_s^T\ h_s]`."""
        return np.einsum("svj,sv->sj", np.transpose(self.simplex_inverse_, (0, 2, 1)),
                         self.values_[self.simplices_])

    def jacobian(self, X, method: str = "taylor"):
        """Gradient (identical for both interpretations), shape ``(N, 1, n)``."""
        X = np.atleast_2d(np.asarray(X, float))
        s = self.find_simplex(X)
        G = self.local_parameters()[s, :-1].copy()
        # outside the data box the model is evaluated at the clipped input: zero derivative there
        out = (X < self.input_min_) | (X > self.input_max_)
        G[out] = 0.0
        return G[:, None, :]

    def _lpv_offset(self, X):
        s = self.find_simplex(X)
        return self.local_parameters()[s, -1][:, None]

    def simplex_maps(self):
        """``(vertices, M)`` per simplex: local parameters are ``M @ values_[vertices]``."""
        return [(self.simplices_[s], self.simplex_inverse_[s]) for s in range(len(self.simplices_))]


def gradient_constraints(model: MMFModel, lower=None, upper=None, simplices=None) -> LinearConstraints:
    r"""Bounds on the local gradients :math:`\mathbf{g}_s` of selected simplices.

    ``lower``/``upper`` are per-input bounds (``None`` entries: unbounded) or
    callables ``f(s) -> bounds`` of the simplex index.
    """
    M = len(model.nodes_)
    n = model.n_features_in_
    rows, rhs = [], []
    sel = range(len(model.simplices_)) if simplices is None else simplices
    for s in sel:
        verts, Ms = model.simplex_maps()[s]
        lo = lower(s) if callable(lower) else lower
        hi = upper(s) if callable(upper) else upper
        for j in range(n):
            if lo is not None and lo[j] is not None and np.isfinite(lo[j]):
                r = np.zeros(M)
                r[verts] = -Ms[j]
                rows.append(r)
                rhs.append(-lo[j])
            if hi is not None and hi[j] is not None and np.isfinite(hi[j]):
                r = np.zeros(M)
                r[verts] = Ms[j]
                rows.append(r)
                rhs.append(hi[j])
    return LinearConstraints(np.array(rows) if rows else np.zeros((0, M)), np.array(rhs))


def stability_gain_constraints(model: MMFModel, us, ys, *, u_index: int = 0, y_index: int = 1,
                               monotone_eps: float = 1e-6, a_max: float = 0.995, gain_margin: float = 0.0,
                               gain_constraints: bool = True, g_max: float = 100.0) -> LinearConstraints:
    r"""Prior knowledge of the MMF pH model of the book (Example 4.10).

    For a first-order model :math:`y(k+1)=f(u(k),y(k))` with inputs
    ``[u, y]``:

    * monotonicity: :math:`\partial f/\partial u>0`, :math:`\partial f/\partial y>0` in every simplex;
    * stability in the simplices crossed by the steady-state curve
      ``(us, ys)``: :math:`\partial f/\partial y\le a_{\max}<1`;
    * static gain :math:`K=g_u/(1-g_y)` within the range of the slopes of
      the steady-state curve inside these simplices:
      :math:`g_u-K_{\min}(1-g_y)\ge0`, :math:`g_u-K_{\max}(1-g_y)\le0`.
    """
    us = np.ravel(us)
    ys = np.ravel(ys)
    K = np.diff(ys) / np.diff(us)
    pts = np.zeros((len(us), 2))
    pts[:, u_index], pts[:, y_index] = us, ys
    S = model.find_simplex(pts)
    M = len(model.nodes_)
    rows, rhs = [], []
    for s, (verts, Ms) in enumerate(model.simplex_maps()):
        on_curve = np.flatnonzero(S[:-1] == s)
        for j in (u_index, y_index):            # monotone increasing
            r = np.zeros(M)
            r[verts] = -Ms[j]
            rows.append(r)
            rhs.append(-monotone_eps)
        r = np.zeros(M)
        r[verts] = Ms[u_index]
        rows.append(r)
        rhs.append(g_max)
        r = np.zeros(M)
        r[verts] = Ms[y_index]
        rows.append(r)
        rhs.append(a_max if on_curve.size else g_max)
        if on_curve.size and gain_constraints:
            kmin, kmax = K[on_curve].min() * (1 - gain_margin), K[on_curve].max() * (1 + gain_margin)
            r = np.zeros(M)
            r[verts] = -Ms[u_index] - kmin * Ms[y_index]
            rows.append(r)
            rhs.append(-kmin)
            r = np.zeros(M)
            r[verts] = Ms[u_index] + kmax * Ms[y_index]
            rows.append(r)
            rhs.append(kmax)
    return LinearConstraints(np.array(rows), np.array(rhs))
