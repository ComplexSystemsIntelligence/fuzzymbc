# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Steady-state and local stability analysis of dynamic fuzzy models (book Sections 3.2.2–3.2.3).

The local linear models of a dynamic TS model can be read in two ways
(book Section 2.6): as *local* linearizations frozen at an operating point
(LPV interpretation, :math:`\sum_i\bar\beta_i\boldsymbol\theta_i`) or by the
Taylor expansion of the whole model. Along the steady-state curve both are
computed here, together with the steady-state gain and the poles, which
makes the effect of local versus global identification visible.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

__all__ = ["rule_poles", "operating_point_analysis"]


def rule_poles(narx):
    """Poles and static gains of the local ARX models of every rule of a :class:`~fuzzymbc.dynamic.FuzzyNARX` model.

    Meaningful when the consequents were estimated locally
    (``interpretation_ == "local"``).
    """
    from ..dynamic.arx import ARXModel

    ts = narx.model_
    rows = []
    for i in range(ts.n_rules_):
        J = ts.coef_[i]
        d = ts.intercept_[i]
        arx = ARXModel.from_regression(J, d, narx.na, narx.nb, narx.nk, narx.n_outputs_, narx.n_inputs_)
        poles = arx.poles
        try:
            gain = arx.dcgain.ravel()
        except np.linalg.LinAlgError:
            gain = np.full(narx.n_outputs_ * narx.n_inputs_, np.nan)
        rows.append({"rule": i + 1, "max |pole|": float(np.max(np.abs(poles))),
                     "stable": bool(np.all(np.abs(poles) < 1)),
                     "poles": np.round(poles, 4), "static gain": np.round(gain, 4)})
    return pd.DataFrame(rows).set_index("rule")


def operating_point_analysis(narx, us_grid, input_index: int = 0, u_nominal=None):
    """Steady state, steady-state gain and local poles (LPV and Taylor) along a grid of steady-state inputs.

    Returns
    -------
    pandas.DataFrame
        Columns ``u_s``, ``y_s``, ``gain`` (derivative of the steady-state
        curve), ``gain_lpv``, ``gain_taylor`` (static gains of the extracted
        local models) and the largest pole magnitudes of both local models.
    """
    m = narx.n_inputs_
    u_nom = np.zeros(m) if u_nominal is None else np.atleast_1d(u_nominal).astype(float)
    rows, guess = [], None
    for us in np.atleast_1d(us_grid):
        u = u_nom.copy()
        u[input_index] = us
        ys = np.atleast_1d(narx.steady_state(u, guess))
        guess = ys
        Y = np.tile(ys, (max(narx.na, 1), 1))
        U = np.tile(u, (narx.nk + narx.nb, 1))
        row = {"u_s": us, "y_s": ys[0]}
        g = narx.steady_state_gain(u)[0, input_index]
        row["gain"] = g
        for meth in ("lpv", "taylor"):
            arx = narx.local_arx(Y, U, method=meth)
            try:
                row[f"gain_{meth}"] = float(arx.dcgain[0, input_index])
            except np.linalg.LinAlgError:
                row[f"gain_{meth}"] = np.nan
            row[f"|pole|_{meth}"] = float(np.max(np.abs(arx.poles)))
        rows.append(row)
    return pd.DataFrame(rows)
