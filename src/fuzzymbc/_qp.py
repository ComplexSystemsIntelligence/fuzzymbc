# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Dense quadratic programming used by constrained identification and MPC.

All constrained estimators and predictive controllers of the package solve
problems of the form

.. math::
    \min_{\mathbf{x}}\ \tfrac12\mathbf{x}^T\mathbf{H}\mathbf{x}+\mathbf{f}^T\mathbf{x}
    \quad\text{s.t.}\quad \mathbf{A}\mathbf{x}\le\mathbf{b},\
    \mathbf{A}_{eq}\mathbf{x}=\mathbf{b}_{eq},\ \mathbf{l}\le\mathbf{x}\le\mathbf{u},

the convention of MATLAB's ``quadprog`` used in the original book code.
OSQP is the solver; the solution is polished and checked, so that
the result is accurate enough for parameter estimation as well.
"""

from __future__ import annotations

import contextlib
import io
import os
import sys
from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp

__all__ = ["QPResult", "QPError", "solve_qp"]


class QPError(RuntimeError):
    """Raised when a quadratic program has no acceptable solution."""


@dataclass
class QPResult:
    """Solution of a quadratic program.

    ``success`` is true only if the solver reports a solution, the solution
    is finite and it satisfies the constraints within ``tolerance`` (in the
    units of the equilibrated constraint rows). Callers must not use ``x``
    when ``success`` is false: for an infeasible problem it is not a
    solution of anything.
    """

    x: np.ndarray
    status: str
    objective: float
    max_violation: float
    tolerance: float = 1e-6

    @property
    def success(self) -> bool:
        return (self.status in ("solved", "solved inaccurate", "unconstrained")
                and bool(np.all(np.isfinite(self.x)))
                and self.max_violation <= self.tolerance)

    def checked(self, what: str = "quadratic program") -> np.ndarray:
        """Return ``x`` if the solution is acceptable, otherwise raise :class:`QPError`."""
        if not self.success:
            raise QPError(f"{what} has no acceptable solution (status '{self.status}', "
                          f"constraint violation {self.max_violation:.3g})")
        return self.x


@contextlib.contextmanager
def _quiet():
    """Silence the C-level messages OSQP prints on stdout even with ``verbose=False``."""
    fd = 1                                    # the C library writes to file descriptor 1
    try:
        sys.stdout.flush()
    except (AttributeError, ValueError, OSError):
        pass
    saved = os.dup(fd)
    devnull = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(devnull, fd)
        with contextlib.redirect_stdout(io.StringIO()):
            yield
    finally:
        os.dup2(saved, fd)
        os.close(devnull)
        os.close(saved)


def _stack(rows):
    rows = [r for r in rows if r is not None and r[0].shape[0] > 0]
    if not rows:
        return None, None, None
    A = np.vstack([r[0] for r in rows])
    lo = np.concatenate([r[1] for r in rows])
    hi = np.concatenate([r[2] for r in rows])
    return A, lo, hi


def solve_qp(H, f, A=None, b=None, Aeq=None, beq=None, lb=None, ub=None, x0=None,
             eps: float = 1e-10, max_iter: int = 200000) -> QPResult:
    """Solve a convex quadratic program (``quadprog`` convention).

    Parameters
    ----------
    H : (n, n) array_like
        Symmetric positive semidefinite Hessian.
    f : (n,) array_like
        Linear term.
    A, b : array_like, optional
        Inequality constraints ``A x <= b``.
    Aeq, beq : array_like, optional
        Equality constraints ``Aeq x = beq``.
    lb, ub : array_like, optional
        Bounds; ``None`` or ``±inf`` entries mean no bound.
    x0 : array_like, optional
        Warm start.

    Returns
    -------
    QPResult

    Examples
    --------
    >>> r = solve_qp(np.eye(2), [-1.0, -1.0], A=[[1.0, 1.0]], b=[1.0])
    >>> np.round(r.x, 6)
    array([0.5, 0.5])
    """
    H = np.atleast_2d(np.asarray(H, dtype=float))
    f = np.asarray(f, dtype=float).ravel()
    n = f.size
    H = 0.5 * (H + H.T)
    rows = []
    if A is not None and np.size(A) > 0:
        A = np.atleast_2d(np.asarray(A, dtype=float))
        b = np.asarray(b, dtype=float).ravel()
        rows.append((A, np.full(b.size, -np.inf), b))
    if Aeq is not None and np.size(Aeq) > 0:
        Aeq = np.atleast_2d(np.asarray(Aeq, dtype=float))
        beq = np.asarray(beq, dtype=float).ravel()
        rows.append((Aeq, beq, beq))
    if lb is not None or ub is not None:
        lo = np.full(n, -np.inf) if lb is None else np.broadcast_to(np.asarray(lb, float), (n,)).copy()
        hi = np.full(n, np.inf) if ub is None else np.broadcast_to(np.asarray(ub, float), (n,)).copy()
        keep = np.isfinite(lo) | np.isfinite(hi)
        if keep.any():
            rows.append((np.eye(n)[keep], lo[keep], hi[keep]))
    C, lo, hi = _stack(rows)
    if C is not None:                      # row equilibration: OSQP is sensitive to badly scaled rows
        rn = np.linalg.norm(C, axis=1)
        rn[rn == 0] = 1.0
        C, lo, hi = C / rn[:, None], lo / rn, hi / rn
    if C is None:
        x = np.linalg.lstsq(H, -f, rcond=None)[0]
        # a singular Hessian may leave the problem unbounded: check stationarity H x + f = 0
        resid = float(np.linalg.norm(H @ x + f)) / (1.0 + float(np.linalg.norm(f)))
        status = "unconstrained" if resid <= 1e-8 else "unbounded"
        return QPResult(x, status, float(0.5 * x @ H @ x + f @ x), 0.0)

    import osqp

    # scale the problem so that OSQP's absolute tolerances are meaningful
    s = max(1.0, float(np.max(np.abs(H))))
    prob = osqp.OSQP()
    with _quiet():
        prob.setup(P=sp.csc_matrix(np.triu(H / s)), q=f / s, A=sp.csc_matrix(C), l=lo, u=hi,
                   eps_abs=eps, eps_rel=eps, max_iter=max_iter, polishing=True, verbose=False,
                   polish_refine_iter=10)
        if x0 is not None:
            prob.warm_start(x=np.asarray(x0, float).ravel())
        res = prob.solve()
    x = np.asarray(res.x, dtype=float) if res.x is not None else np.full(n, np.nan)
    status = str(res.info.status)
    if not np.all(np.isfinite(x)):
        return QPResult(x, status, float("nan"), float("inf"))
    Cx = C @ x
    viol = float(max(0.0, np.max(np.maximum(lo - Cx, Cx - hi))))
    bounds = np.concatenate([lo[np.isfinite(lo)], hi[np.isfinite(hi)]])
    tol = 1e-6 * (1.0 + (float(np.max(np.abs(bounds))) if bounds.size else 0.0))
    return QPResult(x, status, float(0.5 * x @ H @ x + f @ x), viol, tol)
