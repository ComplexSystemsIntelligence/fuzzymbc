# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Model structure identification (book Section 4.3).

* :func:`ols_selection` — forward regressor selection by orthogonal least
  squares with the error reduction ratio (Chen, Billings & Luo 1989), used
  in the book to select consequent regressors and rules (Abonyi, Roubos,
  Babuška & Szeifert 2003);
* :func:`select_model_order` — model-free selection of the NARX orders
  :math:`n_a, n_b` by false nearest neighbors with a clustering-based
  threshold (Feil, Abonyi & Szeifert, *J. Process Control* 14 (2004)
  593–602), delegated to :func:`fuzzyclust.timeseries.fnn_model_order`;
* :func:`rule_reduction_ols` — ranking of the rules of a TS model by the
  error reduction ratio of their firing-strength-weighted regressors.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

__all__ = ["ols_selection", "select_model_order", "rule_reduction_ols"]


def ols_selection(Phi, y, n_select=None, names=None, tol: float = 1e-10):
    r"""Forward orthogonal least squares regressor selection (FROLS).

    At every step the candidate with the largest error reduction ratio

    .. math::
        \mathrm{ERR}_j=\frac{(\mathbf w_j^T\mathbf y)^2}{(\mathbf w_j^T\mathbf w_j)(\mathbf y^T\mathbf y)}

    is selected, where :math:`\mathbf w_j` is the candidate orthogonalized
    against the already selected regressors (modified Gram–Schmidt).

    Returns
    -------
    pandas.DataFrame
        Selected regressors in order, with their ERR and cumulative ERR.

    Examples
    --------
    >>> rng = np.random.default_rng(0)
    >>> X = rng.normal(size=(200, 5)); y = 2 * X[:, 3] - X[:, 1]
    >>> ols_selection(X, y, 2)["index"].tolist()
    [3, 1]
    """
    Phi = np.asarray(Phi, float)
    y = np.asarray(y, float).ravel()
    n = Phi.shape[1]
    names = names or [f"x{j + 1}" for j in range(n)]
    n_select = n if n_select is None else min(n_select, n)
    W = Phi.copy()
    yy = y @ y
    chosen, errs = [], []
    remaining = list(range(n))
    for _ in range(n_select):
        best, best_err = None, -1.0
        for j in remaining:
            w = W[:, j]
            ww = w @ w
            if ww < tol * max(1.0, Phi[:, j] @ Phi[:, j]):
                continue
            e = (w @ y) ** 2 / (ww * yy)
            if e > best_err:
                best, best_err = j, e
        if best is None:
            break
        chosen.append(best)
        errs.append(best_err)
        remaining.remove(best)
        wb = W[:, best] / np.linalg.norm(W[:, best])
        for j in remaining:
            W[:, j] -= (wb @ W[:, j]) * wb
    return pd.DataFrame({"index": chosen, "regressor": [names[j] for j in chosen], "ERR": errs,
                         "cumulative ERR": np.cumsum(errs)})


def select_model_order(u, y, max_na: int = 4, max_nb: int = 4, **kwargs):
    """Clustering-based false-nearest-neighbor model order selection (Feil et al. 2004).

    Thin wrapper of :func:`fuzzyclust.timeseries.fnn_model_order`; see its
    documentation for the parameters and the returned object.
    """
    from fuzzyclust.timeseries import fnn_model_order

    return fnn_model_order(np.ravel(y), np.ravel(u), max_na=max_na, max_nb=max_nb, **kwargs)


def rule_reduction_ols(model, X, y):
    r"""Rank the rules of a fitted :class:`~fuzzymbc.ts.TSModel` by OLS on the weighted regressors.

    The candidate regressors of rule :math:`i` are
    :math:`\bar\beta_i(\mathbf z)[\mathbf x^T\ 1]`; the summed ERR of each
    rule measures its contribution, small values indicate redundant rules.
    """
    X = np.atleast_2d(np.asarray(X, float))
    B = model.firing_strengths(X)
    Xe = model._extend(X)
    c, p1 = B.shape[1], Xe.shape[1]
    Phi = (B[:, :, None] * Xe[:, None, :]).reshape(len(X), c * p1)
    tab = ols_selection(Phi, y)
    tab["rule"] = tab["index"] // p1 + 1
    out = tab.groupby("rule")["ERR"].sum().sort_values(ascending=False)
    return out.to_frame("ERR")
