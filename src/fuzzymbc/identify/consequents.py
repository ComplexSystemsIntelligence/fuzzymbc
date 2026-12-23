# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Estimation of the rule consequents of Takagi–Sugeno fuzzy models (book Section 4.2).

The TS model :math:`\hat y=\sum_{i=1}^c\bar\beta_i(\mathbf{z})\,
\boldsymbol{\theta}_i^T\boldsymbol{\varphi}_e` (with
:math:`\boldsymbol{\varphi}_e=[\boldsymbol{\varphi}^T\ 1]^T`) is linear in the
consequent parameters, so they follow from (weighted, constrained) least
squares. Two classical objectives exist:

* **global** estimation minimizes the prediction error of the whole model,
  :math:`J_g=\sum_k(y_k-\sum_i\bar\beta_{ik}\boldsymbol{\theta}_i^T\boldsymbol{\varphi}_{e,k})^2`;
* **local** estimation fits every rule as a local model weighted by its
  firing strength, :math:`J_l=\sum_i\sum_k\bar\beta_{ik}
  (y_k-\boldsymbol{\theta}_i^T\boldsymbol{\varphi}_{e,k})^2`.

Only locally estimated consequents can be read as local linearizations of the
modeled system (they keep their meaning one by one, the LPV interpretation);
globally estimated ones are good predictors whose individual rules may be
physically meaningless (Abonyi & Babuška 2000). The ``combined`` objective
:math:`(1-w)J_g+wJ_l` trades the two.

Parameter layout (as in the book's MATLAB code): for one output the vector
:math:`\boldsymbol{\theta}=[\boldsymbol{\theta}_1^T,\dots,\boldsymbol{\theta}_c^T]^T`
is rule-major, every :math:`\boldsymbol{\theta}_i` ends with the offset.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .._qp import QPError, solve_qp

__all__ = [
    "LinearConstraints", "regression_matrices", "estimate_consequents",
    "recursive_least_squares", "project_onto_constraints",
]


@dataclass
class LinearConstraints:
    r"""Linear (in)equality constraints on a parameter vector.

    ``A @ theta <= b``, ``Aeq @ theta == beq`` and ``lb <= theta <= ub``.
    Constraint sets can be combined with ``+``.
    """

    A: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    b: np.ndarray = field(default_factory=lambda: np.zeros(0))
    Aeq: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    beq: np.ndarray = field(default_factory=lambda: np.zeros(0))
    lb: np.ndarray | None = None
    ub: np.ndarray | None = None
    names: list = field(default_factory=list)

    def __post_init__(self):
        self.A = np.atleast_2d(np.asarray(self.A, float))
        self.b = np.asarray(self.b, float).ravel()
        self.Aeq = np.atleast_2d(np.asarray(self.Aeq, float))
        self.beq = np.asarray(self.beq, float).ravel()

    @property
    def n_params(self):
        for M in (self.A, self.Aeq):
            if M.size:
                return M.shape[1]
        for v in (self.lb, self.ub):
            if v is not None:
                return np.size(v)
        return 0

    @property
    def is_empty(self) -> bool:
        return self.A.size == 0 and self.Aeq.size == 0 and self.lb is None and self.ub is None

    def __add__(self, other: LinearConstraints) -> LinearConstraints:
        n = max(self.n_params, other.n_params)

        def cat(M1, M2):
            M1 = M1 if M1.size else np.zeros((0, n))
            M2 = M2 if M2.size else np.zeros((0, n))
            return np.vstack([M1, M2])

        def bound(v1, v2, op):
            if v1 is None:
                return v2
            if v2 is None:
                return v1
            return op(v1, v2)

        return LinearConstraints(cat(self.A, other.A), np.concatenate([self.b, other.b]),
                                 cat(self.Aeq, other.Aeq), np.concatenate([self.beq, other.beq]),
                                 bound(self.lb, other.lb, np.maximum), bound(self.ub, other.ub, np.minimum),
                                 self.names + other.names)

    def violation(self, theta) -> float:
        """Largest constraint violation at ``theta`` (0 if feasible)."""
        theta = np.ravel(theta)
        v = 0.0
        if self.A.size:
            v = max(v, float(np.max(self.A @ theta - self.b)))
        if self.Aeq.size:
            v = max(v, float(np.max(np.abs(self.Aeq @ theta - self.beq))))
        if self.lb is not None:
            v = max(v, float(np.max(self.lb - theta)))
        if self.ub is not None:
            v = max(v, float(np.max(theta - self.ub)))
        return max(v, 0.0)


def regression_matrices(B, Xe, y, estimation: str = "global", local_weight: float = 0.5):
    r"""Stacked regression problem :math:`\boldsymbol{\Phi}\boldsymbol{\theta}\approx\mathbf{t}`.

    Parameters
    ----------
    B : (N, c) array
        Normalized firing strengths :math:`\bar\beta_{ik}`.
    Xe : (N, p+1) array
        Extended consequent regressors (last column ones).
    y : (N,) array
        Target.
    estimation : {"global", "local", "combined"}

    Returns
    -------
    Phi, t : arrays whose least-squares solution is the rule-major
        parameter vector of length ``c * (p+1)``.
    """
    B = np.asarray(B, float)
    Xe = np.asarray(Xe, float)
    y = np.asarray(y, float).ravel()
    N, c = B.shape
    p1 = Xe.shape[1]
    if estimation == "global":
        Phi = (B[:, :, None] * Xe[:, None, :]).reshape(N, c * p1)
        return Phi, y
    if estimation == "local":
        Phi = np.zeros((N * c, c * p1))
        t = np.zeros(N * c)
        for i in range(c):
            w = np.sqrt(B[:, i])
            Phi[i * N:(i + 1) * N, i * p1:(i + 1) * p1] = w[:, None] * Xe
            t[i * N:(i + 1) * N] = w * y
        return Phi, t
    if estimation == "combined":
        Pg, tg = regression_matrices(B, Xe, y, "global")
        Pl, tl = regression_matrices(B, Xe, y, "local")
        wg, wl = np.sqrt(1.0 - local_weight), np.sqrt(local_weight)
        return np.vstack([wg * Pg, wl * Pl]), np.concatenate([wg * tg, wl * tl])
    raise ValueError(f"unknown estimation {estimation!r}")


def estimate_consequents(B, Xe, Y, estimation: str = "global", local_weight: float = 0.5,
                         constraints: LinearConstraints | None = None, ridge: float = 0.0,
                         return_info: bool = False):
    r"""Least-squares (or quadratic-programming) estimate of the consequents.

    Parameters
    ----------
    B : (N, c) array
        Normalized firing strengths.
    Xe : (N, p+1) array
        Extended regressors; a zero-order model uses a single column of ones.
    Y : (N,) or (N, q) array
        Targets; with ``q > 1`` outputs the problem decouples per output.
    constraints : LinearConstraints or list of them, optional
        Linear constraints on the rule-major parameter vector of one output
        (a list gives one set per output). With constraints the estimate is
        the solution of the quadratic program of the book (Section 4.2.4).
    ridge : float
        Tikhonov regularization :math:`\rho\|\boldsymbol\theta\|^2` (keeps
        rules that receive no data well defined).

    Returns
    -------
    theta : (c, p+1, q) array
    """
    Y = np.asarray(Y, float)
    Y2 = Y.reshape(len(Y), -1)
    c, p1, q = B.shape[1], Xe.shape[1], Y2.shape[1]
    theta = np.zeros((c, p1, q))
    info = []
    for o in range(q):
        Phi, t = regression_matrices(B, Xe, Y2[:, o], estimation, local_weight)
        cons = constraints[o] if isinstance(constraints, (list, tuple)) else constraints
        if cons is None or cons.is_empty:
            if ridge > 0:
                H = Phi.T @ Phi + ridge * np.eye(Phi.shape[1])
                th = np.linalg.solve(H, Phi.T @ t)
            else:
                th = np.linalg.lstsq(Phi, t, rcond=None)[0]
            info.append(None)
        else:
            H = 2 * (Phi.T @ Phi + ridge * np.eye(Phi.shape[1]))
            f = -2 * Phi.T @ t
            res = solve_qp(H, f, cons.A if cons.A.size else None, cons.b if cons.A.size else None,
                           cons.Aeq if cons.Aeq.size else None, cons.beq if cons.Aeq.size else None,
                           cons.lb, cons.ub)
            th = res.checked("constrained consequent estimation")
            info.append(res)
        theta[:, :, o] = th.reshape(c, p1)
    return (theta, info) if return_info else theta


def rls_update(theta, P, phi, target, forgetting: float = 1.0, max_trace: float = np.inf):
    r"""One step of recursive least squares with exponential forgetting; returns ``(theta, P)``.

    Above ``max_trace`` the forgetting is switched off (:math:`\lambda=1`). Without this
    safeguard :math:`\mathbf{P}` grows exponentially while the regressors carry no new
    information (steady operation), and the next informative sample spoils the estimate.
    """
    lam = 1.0 if np.trace(P) > max_trace else forgetting
    Pphi = P @ phi
    den = lam + phi @ Pphi
    theta = theta + Pphi * (target - phi @ theta) / den
    P = (P - np.outer(Pphi, Pphi) / den) / lam
    return theta, 0.5 * (P + P.T)


def recursive_least_squares(Phi, t, forgetting: float = 1.0, theta0=None, P0: float = 1e5, max_trace="auto"):
    r"""Recursive least squares with exponential forgetting.

    .. math::
        \boldsymbol\theta_k=\boldsymbol\theta_{k-1}+\frac{\mathbf{P}_{k-1}\boldsymbol\varphi_k
        (t_k-\boldsymbol\varphi_k^T\boldsymbol\theta_{k-1})}{\lambda+\boldsymbol\varphi_k^T
        \mathbf{P}_{k-1}\boldsymbol\varphi_k},\quad
        \mathbf{P}_k=\frac1\lambda\Big(\mathbf{P}_{k-1}-\frac{\mathbf{P}_{k-1}\boldsymbol\varphi_k
        \boldsymbol\varphi_k^T\mathbf{P}_{k-1}}{\lambda+\boldsymbol\varphi_k^T\mathbf{P}_{k-1}\boldsymbol\varphi_k}\Big)

    ``max_trace`` protects against wind-up (see :func:`rls_update`): ``"auto"`` stops the
    forgetting above ten times the initial trace of :math:`\mathbf{P}`, a number sets the
    limit, ``None`` removes it. With a diffuse start (a large ``P0``) the automatic limit is
    high too; set a number if the regressors may stay constant for long.

    Returns
    -------
    theta : (n,) array
        Final estimate.
    P : (n, n) array
        Final covariance matrix (needed by :func:`project_onto_constraints`).
    """
    Phi = np.atleast_2d(np.asarray(Phi, float))
    t = np.ravel(t)
    n = Phi.shape[1]
    theta = np.ones(n) if theta0 is None else np.asarray(theta0, float).copy()
    P = np.eye(n) * P0
    limit = rls_trace_limit(max_trace, P)
    for phi, tk in zip(Phi, t):
        theta, P = rls_update(theta, P, phi, tk, forgetting, limit)
    return theta, P


def rls_trace_limit(max_trace, P0) -> float:
    """Trace of P above which the forgetting stops: ``"auto"`` is ten times the initial trace."""
    if max_trace is None:
        return np.inf
    if isinstance(max_trace, str):
        if max_trace != "auto":
            raise ValueError("max_trace must be a number, 'auto' or None")
        return 10.0 * float(np.trace(P0))
    return float(max_trace)


def project_onto_constraints(theta, P, constraints: LinearConstraints):
    r"""Project an (R)LS estimate onto a constraint set (MATLAB ``consproject``).

    Solves :math:`\min_{\boldsymbol\theta}(\boldsymbol\theta-\hat{\boldsymbol\theta})^T
    \mathbf{P}^{-1}(\boldsymbol\theta-\hat{\boldsymbol\theta})` subject to the
    constraints, i.e. finds the constrained parameters that are most likely
    given the covariance of the unconstrained estimate. With equality
    constraints only, the solution is explicit:
    :math:`\boldsymbol\theta=\hat{\boldsymbol\theta}-\mathbf{P}\mathbf{L}^T
    (\mathbf{L}\mathbf{P}\mathbf{L}^T)^{-1}(\mathbf{L}\hat{\boldsymbol\theta}-\mathbf{c})`.
    """
    theta = np.ravel(theta).astype(float)
    P = np.asarray(P, float)
    P = 0.5 * (P + P.T)
    if constraints.A.size == 0 and constraints.lb is None and constraints.ub is None:
        L, cvec = constraints.Aeq, constraints.beq
        H = L @ P @ L.T
        out = theta - P @ L.T @ np.linalg.solve(H, L @ theta - cvec)
        if not np.all(np.isfinite(out)):
            raise QPError("projection onto the equality constraints failed")
        return out
    W = np.linalg.pinv(P)
    W = 0.5 * (W + W.T)
    res = solve_qp(2 * W, -2 * W @ theta,
                   constraints.A if constraints.A.size else None, constraints.b if constraints.A.size else None,
                   constraints.Aeq if constraints.Aeq.size else None,
                   constraints.beq if constraints.Aeq.size else None, constraints.lb, constraints.ub)
    return res.checked("projection onto the constraints")
