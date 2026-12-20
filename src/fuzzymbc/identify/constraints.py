# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Prior knowledge as linear constraints on the consequent parameters (book Section 4.2.4).

Every rule of a dynamic SISO TS model carries a local ARX model

.. math::
    y(k+1)=a_1^i y(k)+\dots+a_{n_a}^i y(k-n_a+1)+b_1^i u(k-n_d)+\dots+b_{n_b}^i u(k-n_d-n_b+1)+c^i,

parameter vector :math:`\boldsymbol\theta_i=[a_1^i,\dots,a_{n_a}^i,b_1^i,\dots,b_{n_b}^i,c^i]^T`.
Qualitative knowledge about the process translates into linear inequalities
and equalities on these parameters (Abonyi, Babuška, Verbruggen & Szeifert,
*Int. J. Systems Science* 31 (2000) 657–667):

* **stability** of every local model (necessary and sufficient for
  :math:`n_a\le2` via the bilinear transformation; for higher orders the
  linear conditions are necessary only);
* **static gain** bounds :math:`g_{\min}\le\sum b/(1-\sum a)\le g_{\max}`;
* **settling time** bounds for first- and second-order local models;
* **steady-state output** bounds at given steady-state inputs;
* **Hammerstein structure**: identical denominators in all rules;
* **sign pattern** of the autoregressive coefficients (a correctly sampled
  overdamped process has :math:`a_1>0, a_2<0, \dots`).

:func:`arx_constraints` returns the constraint set in the layout used by
:func:`~fuzzymbc.identify.consequents.estimate_consequents`. This is a faithful
port of the MATLAB function ``gener.m`` distributed with the 2003 book.
"""

from __future__ import annotations

from math import comb

import numpy as np

from .consequents import LinearConstraints

__all__ = ["arx_constraints", "stability_conditions", "grid_monotonicity", "bounds_constraints"]


def stability_conditions(na: int, kind: str = "book", margin: float = 1e-6):
    r"""Linear stability conditions :math:`\mathbf{G}\mathbf{a}\le\mathbf{h}` for an AR polynomial.

    For :math:`A(z)=z^{n_a}-a_1z^{n_a-1}-\dots-a_{n_a}` two sets of linear
    conditions are available:

    * ``kind="exact"`` (:math:`n_a\le2` only): the strict Schur region, the
      open interval :math:`|a_1|<1` or the interior of the stability triangle
      :math:`a_2>-1,\ a_1+a_2<1,\ a_2-a_1<1`. The strict inequalities are
      imposed with the safety ``margin`` (the closed region would admit a
      root on the unit circle, e.g. :math:`a_1=1`, whose static gain is
      undefined).
    * ``kind="book"``: the legacy conditions of the 2003 book (``gener.m``).
      The bilinear map :math:`z=(1+w)/(1-w)` gives coefficients that are
      linear in :math:`\mathbf{a}`; their positivity is combined with the
      positivity of the coefficients of :math:`A(1-s)`. For :math:`n_a=1` the
      region is :math:`0\le a_1\le1`; for :math:`n_a=2` it is an inner part of
      the stability triangle that still admits complex poles (e.g.
      :math:`\mathbf a=(0.3,-0.1)`, poles :math:`0.15\pm0.278i`); for
      :math:`n_a\ge3` the conditions are *not* sufficient: the fourth-order
      polynomial with :math:`\mathbf a=(2,-2.98,1.98,-0.494)` satisfies them
      with poles outside the unit circle. Use them as a screening step and
      check the roots of every fitted polynomial
      (:func:`fuzzymbc.analysis.rule_poles`).

    Returns
    -------
    G : (m, na) array, h : (m,) array
    """
    n = na
    if kind == "exact":
        if na == 1:
            return np.array([[1.0], [-1.0]]), np.full(2, 1.0 - margin)
        if na == 2:
            return np.array([[0.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]), np.full(3, 1.0 - margin)
        raise ValueError("exact linear stability conditions exist for na <= 2 only")
    L = np.zeros((n + 1, n + 1))
    R = np.zeros((n + 1, n + 1))
    for i in range(n + 1):
        for j in range(n + 1):
            if i >= j:
                L[i, j] = (-1) ** (i - j) * comb(n - j, i - j) * 2 ** (n - i)
            if j >= i:
                R[i, j] = (-1) ** i * comb(j, i)
    T = np.vstack([R, R @ L])
    return T[:, 1:], T[:, 0]


def arx_constraints(n_rules: int, na: int, nb: int, *, stable=False, hammerstein: bool = False,
                    gain=None, settling=None, steady_state=None, sign_pattern: bool = False,
                    nonnegative_b: bool = False) -> LinearConstraints:
    r"""Constraints on the local ARX models of a SISO dynamic TS model.

    Parameters
    ----------
    n_rules, na, nb : int
        Number of rules and orders of the local models.
    stable : bool or {"book", "exact"}
        Stability of every local model (see :func:`stability_conditions`;
        ``True`` means ``"book"``).
    hammerstein : bool
        Equal autoregressive coefficients in all rules (the dynamics do not
        depend on the operating point, a Hammerstein system).
    gain : (gmin, gmax), optional
        Per-rule bounds on the static gain (arrays of length ``n_rules`` or scalars).
    settling : (tmin, tmax, Ts), optional
        Per-rule bounds on the (99%) settling time, ``na <= 2``.
    steady_state : (us, ysmin, ysmax), optional
        Bounds on the steady-state output of rule ``i`` at input ``us[i]``.
    sign_pattern : bool
        :math:`a_1\ge0,\ a_2\le0,\dots` (well sampled, overdamped process).
    nonnegative_b : bool
        :math:`b^i_1\ge0` (the input increases the output).

    Examples
    --------
    >>> C = arx_constraints(2, 2, 1, stable=True)
    >>> theta = np.array([1.2, -0.5, 0.1, 0.0, 0.5, -0.1, 0.3, 1.0])   # both stable, real poles
    >>> C.violation(theta) == 0.0
    True
    """
    nr = na + nb + 1
    npar = n_rules * nr
    rows, rhs, names = [], [], []
    eq_rows, eq_rhs = [], []

    def vec(x):
        return np.broadcast_to(np.asarray(x, float), (n_rules,)).astype(float)

    def block(i):
        return i * nr

    if sign_pattern:
        for i in range(n_rules):
            for j in range(na):
                r = np.zeros(npar)
                r[block(i) + j] = -1.0 if j % 2 == 0 else 1.0
                rows.append(r)
                rhs.append(0.0)
                names.append(f"sign a{j + 1} (rule {i + 1})")
    if stable:
        G, h = stability_conditions(na, "book" if stable is True else stable)
        for k in range(G.shape[0]):
            for i in range(n_rules):
                r = np.zeros(npar)
                r[block(i):block(i) + na] = G[k]
                rows.append(r)
                rhs.append(h[k])
                names.append(f"stability {k + 1} (rule {i + 1})")
    if gain is not None:
        gmin, gmax = vec(gain[0]), vec(gain[1])
        for i in range(n_rules):
            q = block(i)
            r = np.zeros(npar)
            r[q:q + na] = -gmin[i]
            r[q + na:q + na + nb] = -1.0
            rows.append(r)
            rhs.append(-gmin[i])
            names.append(f"gain >= {gmin[i]:g} (rule {i + 1})")
            r = np.zeros(npar)
            r[q:q + na] = gmax[i]
            r[q + na:q + na + nb] = 1.0
            rows.append(r)
            rhs.append(gmax[i])
            names.append(f"gain <= {gmax[i]:g} (rule {i + 1})")
    if settling is not None:
        tmin, tmax, Ts = vec(settling[0]), vec(settling[1]), float(settling[2])
        if na == 2:
            rmin = np.exp(-4.6 * Ts / tmin)
            rmax = np.exp(-4.6 * Ts / tmax)
            for i in range(n_rules):
                q = block(i)
                r = np.zeros(npar)
                r[q], r[q + 1] = rmax[i], 1.0
                rows.append(r)
                rhs.append(rmax[i] ** 2)
                names.append(f"settling time <= {tmax[i]:g} (rule {i + 1})")
                r = np.zeros(npar)
                r[q], r[q + 1] = -rmax[i] ** 2, rmin[i] - 2 * rmax[i]
                rows.append(r)
                rhs.append(-rmax[i] ** 2 * rmin[i])
                names.append(f"settling time >= {tmin[i]:g} (rule {i + 1})")
        elif na == 1:
            rmin = np.exp(-Ts / tmin)
            rmax = np.exp(-Ts / tmax)
            for i in range(n_rules):
                r = np.zeros(npar)
                r[block(i)] = 1.0
                rows.append(r)
                rhs.append(rmax[i])
                names.append(f"time constant <= {tmax[i]:g} (rule {i + 1})")
                r = np.zeros(npar)
                r[block(i)] = -1.0
                rows.append(r)
                rhs.append(-rmin[i])
                names.append(f"time constant >= {tmin[i]:g} (rule {i + 1})")
        else:
            raise ValueError("settling-time constraints are available for na <= 2")
    if steady_state is not None:
        us, ysmin, ysmax = vec(steady_state[0]), vec(steady_state[1]), vec(steady_state[2])
        for i in range(n_rules):
            q = block(i)
            r = np.zeros(npar)
            r[q:q + na] = -ysmin[i]
            r[q + na:q + na + nb] = -us[i]
            r[q + na + nb] = -1.0
            rows.append(r)
            rhs.append(-ysmin[i])
            names.append(f"y_s({us[i]:g}) >= {ysmin[i]:g} (rule {i + 1})")
            r = np.zeros(npar)
            r[q:q + na] = ysmax[i]
            r[q + na:q + na + nb] = us[i]
            r[q + na + nb] = 1.0
            rows.append(r)
            rhs.append(ysmax[i])
            names.append(f"y_s({us[i]:g}) <= {ysmax[i]:g} (rule {i + 1})")
    if nonnegative_b:
        for i in range(n_rules):
            r = np.zeros(npar)
            r[block(i) + na] = -1.0
            rows.append(r)
            rhs.append(0.0)
            names.append(f"b1 >= 0 (rule {i + 1})")
    if hammerstein:
        for i in range(n_rules - 1):
            for j in range(na):
                r = np.zeros(npar)
                r[block(i) + j] = 1.0
                r[block(i + 1) + j] = -1.0
                eq_rows.append(r)
                eq_rhs.append(0.0)
                names.append(f"hammerstein a{j + 1} (rules {i + 1},{i + 2})")
    A = np.array(rows) if rows else np.zeros((0, npar))
    Aeq = np.array(eq_rows) if eq_rows else np.zeros((0, npar))
    return LinearConstraints(A, np.array(rhs), Aeq, np.array(eq_rhs), names=names)


def grid_monotonicity(n_sets, min_step: float = 0.0, increasing=True) -> LinearConstraints:
    r"""Monotonicity of a zero-order grid-type TS model (book Example 4.8).

    For a grid of ``n_sets = (m1, m2, ...)`` rules with singleton consequents
    (rule order as in :class:`~fuzzymbc.membership.RuleAntecedent`, the first
    variable changing slowest) neighbouring consequents must increase by at
    least ``min_step`` along every axis (``increasing[j] = False`` reverses
    axis ``j``).
    """
    n_sets = list(np.atleast_1d(n_sets).astype(int))
    inc = np.broadcast_to(np.atleast_1d(increasing), (len(n_sets),))
    step = np.broadcast_to(np.atleast_1d(min_step).astype(float), (len(n_sets),))
    shape = tuple(n_sets)
    n = int(np.prod(shape))
    idx = np.arange(n).reshape(shape)
    rows, rhs = [], []
    for ax in range(len(shape)):
        lo = np.take(idx, range(shape[ax] - 1), axis=ax).ravel()
        hi = np.take(idx, range(1, shape[ax]), axis=ax).ravel()
        sgn = 1.0 if inc[ax] else -1.0
        for a, b in zip(lo, hi):
            r = np.zeros(n)
            r[a], r[b] = sgn, -sgn   # theta_a - theta_b <= -step  (theta_b >= theta_a + step)
            rows.append(r)
            rhs.append(-step[ax])
    return LinearConstraints(np.array(rows), np.array(rhs))


def bounds_constraints(n_params: int, lower=None, upper=None) -> LinearConstraints:
    """Simple bounds on all parameters."""
    lb = None if lower is None else np.broadcast_to(np.asarray(lower, float), (n_params,)).copy()
    ub = None if upper is None else np.broadcast_to(np.asarray(upper, float), (n_params,)).copy()
    return LinearConstraints(np.zeros((0, n_params)), np.zeros(0), lb=lb, ub=ub)
