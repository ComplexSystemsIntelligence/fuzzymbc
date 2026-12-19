# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Parallel distributed compensation (PDC) for fuzzy NARX models.

Every rule of a locally identified fuzzy NARX model is an affine ARX model
whose state-space realization (:meth:`fuzzymbc.dynamic.ARXModel.to_ss`)
has measured states only. The PDC controller blends rule-wise state
feedback gains with the firing strengths of the rules,

.. math::
    u(k)=u_r-\sum_i\bar\beta_i(\mathbf z(k))\,\mathbf K_i\big(\mathbf x(k)-\mathbf x_r\big),

where :math:`(\mathbf x_r,u_r)` is the equilibrium of the fuzzy model at the
set point. The gains come from the LMIs of :func:`fuzzymbc.analysis.pdc_gains`
(Tanaka & Wang 2001), which guarantee stability of the blended homogeneous
local models; the affine terms of the rules make the guarantee local around
the equilibrium, which the closed-loop simulation checks.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from ..dynamic.arx import ARXModel
from .base import Controller, History

__all__ = ["rule_state_space", "PDCController"]


def rule_state_space(narx):
    """State-space matrices ``(F_i, G_i, H, f_i)`` of the local models of every rule of a SISO/MIMO fuzzy NARX model."""
    ts = narx.model_
    out = []
    for i in range(ts.n_rules_):
        arx = ARXModel.from_regression(ts.coef_[i], ts.intercept_[i], narx.na, narx.nb, narx.nk,
                                       narx.n_outputs_, narx.n_inputs_)
        out.append(arx.to_ss())
    return out


class PDCController(Controller):
    """PDC state feedback around the model equilibrium at the (SISO) set point.

    Parameters
    ----------
    narx : fitted FuzzyNARX (locally identified TS model)
    gains : (c, m, n) array
        Rule gains, e.g. from :func:`fuzzymbc.analysis.pdc_gains`.
    u_min, u_max : float
    """

    name = "PDC"

    def __init__(self, narx, gains, u_min=-np.inf, u_max=np.inf):
        self.narx = narx
        self.K = np.asarray(gains, float)
        self.u_min, self.u_max = u_min, u_max
        self._eq = {}

    def equilibrium(self, r):
        r = float(np.ravel(r)[0])
        if r not in self._eq:
            lo, hi = float(self.narx.u_min_[0]), float(self.narx.u_max_[0])
            ur = brentq(lambda u: float(self.narx.steady_state([u], [r])) - r, lo, hi, xtol=1e-10)
            self._eq[r] = ur
        return self._eq[r]

    def reset(self, y0=None, u0=None):
        n = self.narx.lag_ + 2
        self.hist = History(n, y0, u0)
        self.info = {}
        return self

    def step(self, r, y, d=None):
        m = self.narx
        self.hist.push_y(y)
        ur = self.equilibrium(r)
        yr = float(np.ravel(r)[0])
        arx = ARXModel(np.zeros((m.na, 1, 1)), np.zeros((m.nb, 1, 1)), 0.0, m.nk)
        x = arx.state(self.hist.Y[::-1], self.hist.U[::-1])
        xr = arx.state(np.full(max(m.na, 1), yr), np.full(max(arx.n_past_inputs, 1), ur))
        phi = m.regressor(self.hist.Y[::-1], np.vstack([self.hist.U[-1:], self.hist.U[::-1]]))
        beta = m.model_.firing_strengths(phi[None])[0]
        u = ur - float(np.einsum("i,imn,n->m", beta, self.K, x - xr)[0])
        u = float(np.clip(u, self.u_min, self.u_max))
        self.hist.push_u([u])
        return np.array([u])
