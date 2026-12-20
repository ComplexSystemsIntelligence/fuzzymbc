# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Lyapunov stability analysis and parallel distributed compensation (PDC) of TS models.

For a discrete-time TS state-space model
:math:`\mathbf x(k+1)=\sum_i h_i(\mathbf z)\,(\mathbf A_i\mathbf x(k)+\mathbf B_i\mathbf u(k))`
(the homogeneous parts of the local models, e.g. the ARX realizations of a
fuzzy NARX model around an equilibrium):

* :func:`common_lyapunov` searches a common quadratic Lyapunov function,
  :math:`\mathbf P\succ0`, :math:`\mathbf A_i^T\mathbf P\mathbf A_i-\mathbf P\prec0`
  for all :math:`i` (sufficient for global asymptotic stability of the
  unforced fuzzy system);
* :func:`pdc_gains` designs the PDC state feedback
  :math:`\mathbf u=-\sum_ih_i\mathbf K_i\mathbf x` by the LMIs of Tanaka &
  Wang (2001, Chapter 2, discrete-time form): with
  :math:`\mathbf X=\mathbf P^{-1}`, :math:`\mathbf M_i=\mathbf K_i\mathbf X`,

  .. math::
      \begin{bmatrix}\mathbf X & (\mathbf A_i\mathbf X-\mathbf B_i\mathbf M_i)^T\\
      \mathbf A_i\mathbf X-\mathbf B_i\mathbf M_i & \mathbf X\end{bmatrix}\succ0,\quad
      \begin{bmatrix}\mathbf X & \mathbf G_{ij}^T\\ \mathbf G_{ij} & \mathbf X\end{bmatrix}\succeq0,\
      \mathbf G_{ij}=\tfrac12(\mathbf A_i\mathbf X-\mathbf B_i\mathbf M_j+\mathbf A_j\mathbf X-\mathbf B_j\mathbf M_i),

  optionally with a decay rate :math:`\alpha<1` (:math:`\mathbf X` in the
  (1,1) block multiplied by :math:`\alpha^2`).

Requires the optional dependency ``cvxpy`` (``pip install fuzzymbc[lmi]``).

Reference: K. Tanaka, H.O. Wang, *Fuzzy Control Systems Design and Analysis:
A Linear Matrix Inequality Approach*, Wiley, 2001, doi:10.1002/0471224596.
"""

from __future__ import annotations

import numpy as np

__all__ = ["common_lyapunov", "pdc_gains", "pdc_certificate"]


def _cvx():
    try:
        import cvxpy as cp
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError("LMI tools need cvxpy: pip install fuzzymbc[lmi]") from exc
    return cp


def common_lyapunov(A_list, margin: float = 1e-6, solver=None):
    """Common quadratic Lyapunov matrix of discrete-time local models, or ``None`` if the LMIs are infeasible."""
    cp = _cvx()
    n = np.asarray(A_list[0]).shape[0]
    P = cp.Variable((n, n), symmetric=True)
    cons = [P >> np.eye(n)]
    # the scale of P is free: P >= I only normalizes it
    for A in A_list:
        A = np.asarray(A, float)
        cons.append(A.T @ P @ A - P << -margin * np.eye(n))
    prob = cp.Problem(cp.Minimize(cp.trace(P)), cons)
    prob.solve(solver=solver)
    if prob.status not in ("optimal", "optimal_inaccurate"):
        return None
    return np.asarray(P.value)


def pdc_gains(A_list, B_list, decay: float = 1.0, margin: float = 1e-6, small_gains: bool = True, solver=None,
              return_info: bool = False):
    r"""PDC state-feedback gains ``K_i`` (``u = -sum h_i K_i x``) and the Lyapunov matrix ``P``.

    With ``small_gains`` the LMIs are solved with the objective
    :math:`\sum_i\|\mathbf M_i\|_F` (and :math:`\mathbf X\succeq\mathbf I`),
    (and :math:`\mathbf X\succeq\mathbf I`): it keeps the auxiliary matrices
    :math:`\mathbf M_i=\mathbf K_i\mathbf X` small, which in practice gives
    moderate gains, but it is not a minimum-norm criterion on the
    :math:`\mathbf K_i` themselves; otherwise any feasible point is returned.

    The numerical solution is checked afterwards in the original variables
    (:func:`pdc_certificate`); a solution that fails the check is reported as
    infeasible. Rules without support in the data should be removed before
    the design: they add constraints that the closed loop never needs.

    Returns ``(K, P)`` with ``K`` of shape ``(c, m, n)``, or ``(None, None)``
    when infeasible. With ``return_info=True`` a third value, the dictionary
    of :func:`pdc_certificate` plus the solver status, is returned.
    """
    cp = _cvx()
    A_list = [np.asarray(A, float) for A in A_list]
    B_list = [np.asarray(B, float) for B in B_list]
    c = len(A_list)
    n, m = B_list[0].shape
    X = cp.Variable((n, n), symmetric=True)
    M = [cp.Variable((m, n)) for _ in range(c)]
    a2 = decay**2
    cons = [X >> margin * np.eye(n)]

    def block(G):
        return cp.bmat([[a2 * X, G.T], [G, X]])

    for i in range(c):
        G = A_list[i] @ X - B_list[i] @ M[i]
        S = block(G)
        cons.append(0.5 * (S + S.T) >> margin * np.eye(2 * n))
        for j in range(i + 1, c):
            G = 0.5 * (A_list[i] @ X - B_list[i] @ M[j] + A_list[j] @ X - B_list[j] @ M[i])
            S = block(G)
            cons.append(0.5 * (S + S.T) >> 0)
    if small_gains:
        cons.append(X >> np.eye(n))
        obj = cp.Minimize(sum(cp.norm(Mi, "fro") for Mi in M))
    else:
        obj = cp.Minimize(0)
    prob = cp.Problem(obj, cons)
    if solver is None and "CLARABEL" in cp.installed_solvers():
        solver = "CLARABEL"     # interior point: accurate enough for the a posteriori check
    prob.solve(solver=solver)
    if prob.status not in ("optimal", "optimal_inaccurate"):
        info = {"status": prob.status, "ok": False}
        return (None, None, info) if return_info else (None, None)
    Xv = np.asarray(X.value)
    Xi = np.linalg.inv(Xv)
    K = np.array([np.asarray(Mi.value) @ Xi for Mi in M])
    info = pdc_certificate(A_list, B_list, K, Xi, decay)
    info["status"] = prob.status
    info["solver"] = solver
    if not info["ok"]:
        return (None, None, info) if return_info else (None, None)
    return (K, Xi, info) if return_info else (K, Xi)


def pdc_certificate(A_list, B_list, K, P, decay: float = 1.0, tol: float = 1e-8):
    r"""A posteriori check of a PDC design in the original variables.

    With :math:`\mathbf D_{ii}=\mathbf A_i-\mathbf B_i\mathbf K_i` and
    :math:`\mathbf D_{ij}=\tfrac12[(\mathbf A_i-\mathbf B_i\mathbf K_j)+(\mathbf A_j-\mathbf B_j\mathbf K_i)]`
    it evaluates :math:`\lambda_{\max}(\mathbf D_{ij}^T\mathbf P\mathbf D_{ij}-\alpha^2\mathbf P)`
    for every pair. The design is certified when :math:`\mathbf P\succ0`, the
    diagonal values are negative and no value exceeds the round-off
    tolerance ``tol`` (scaled by :math:`\|\mathbf P\|`).

    Returns a dictionary: ``ok``, ``max_eig`` (``(c, c)`` array), ``worst``,
    ``tolerance``, ``P_min_eig`` and ``P_condition``.
    """
    A_list = [np.asarray(A, float) for A in A_list]
    B_list = [np.asarray(B, float) for B in B_list]
    P = np.asarray(P, float)
    c = len(A_list)
    scale = float(np.linalg.norm(P, 2))
    a2 = decay**2
    E = np.full((c, c), np.nan)
    for i in range(c):
        for j in range(i, c):
            D = 0.5 * ((A_list[i] - B_list[i] @ K[j]) + (A_list[j] - B_list[j] @ K[i]))
            Q = D.T @ P @ D - a2 * P
            E[i, j] = E[j, i] = float(np.max(np.linalg.eigvalsh(0.5 * (Q + Q.T))))
    t = tol * scale
    peig = np.linalg.eigvalsh(0.5 * (P + P.T))
    ok = bool(peig[0] > 0 and np.all(np.diag(E) < 0) and np.all(E <= t))
    return {"ok": ok, "max_eig": E, "worst": float(np.nanmax(E)), "tolerance": t,
            "P_min_eig": float(peig[0]), "P_condition": float(peig[-1] / peig[0])}
