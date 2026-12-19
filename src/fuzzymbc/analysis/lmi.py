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

__all__ = ["common_lyapunov", "pdc_gains"]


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


def pdc_gains(A_list, B_list, decay: float = 1.0, margin: float = 1e-6, small_gains: bool = True, solver=None):
    r"""PDC state-feedback gains ``K_i`` (``u = -sum h_i K_i x``) and the Lyapunov matrix ``P``.

    With ``small_gains`` the LMIs are solved with the objective
    :math:`\sum_i\|\mathbf M_i\|_F` (and :math:`\mathbf X\succeq\mathbf I`),
    which returns the least aggressive gains that achieve the decay rate;
    otherwise any feasible point is returned.

    Returns ``(K, P)`` with ``K`` of shape ``(c, m, n)``, or ``(None, None)`` when infeasible.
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
    prob.solve(solver=solver)
    if prob.status not in ("optimal", "optimal_inaccurate"):
        return None, None
    Xv = np.asarray(X.value)
    Xi = np.linalg.inv(Xv)
    K = np.array([np.asarray(Mi.value) @ Xi for Mi in M])
    return K, Xi
