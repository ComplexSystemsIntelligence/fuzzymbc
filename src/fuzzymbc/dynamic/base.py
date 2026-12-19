# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""The common interface of the discrete-time dynamic models (book Chapters 4–5).

Every dynamic model of the package describes a sampled system with input
:math:`\mathbf u(k)` (``m`` inputs) and output :math:`\mathbf y(k)` (``q``
outputs). Whatever its structure (fuzzy NARX, block-oriented, linear ARX),
it answers the same questions, and the controllers use nothing else:

=========================================  ===============================================
method                                     question
=========================================  ===============================================
``predict(u, y)``                          one-step-ahead prediction from measured past
                                           outputs (series-parallel configuration)
``simulate(u, y_init)``                    free-run simulation from the model's own past
                                           outputs (parallel configuration)
``forecast(y_hist, u_hist, u_future)``     multi-step prediction from the current time
                                           over a horizon (what a predictive controller
                                           needs)
``local_model(y_hist, u_hist, u_op, H)``   linearization at the current operating point:
                                           step-response coefficients and, where defined,
                                           the local ARX model
``steady_state(us)``                       equilibrium output for a constant input
=========================================  ===============================================

Histories are arrays with the **oldest sample first** (row ``-1`` is the
newest); ``u_future`` holds :math:`\mathbf u(k),\mathbf u(k+1),\dots`.
"""

from __future__ import annotations

import numpy as np

__all__ = ["DynamicModel"]


class DynamicModel:
    """Mixin with the shared interface and generic fallbacks of the dynamic models."""

    #: number of outputs and inputs (set when fitted)
    n_outputs_: int = 1
    n_inputs_: int = 1

    def forecast(self, y_hist, u_hist, u_future):  # pragma: no cover - abstract
        raise NotImplementedError

    def local_model(self, y_hist, u_hist, u_op, H: int, method: str = "taylor", d=None, h: float = 1e-4):
        r"""Local linear model at the current operating point.

        Returns ``(S, arx)``: the step-response coefficients ``S`` of shape
        ``(H, q, m)`` (response of :math:`\mathbf y(k+j)` to a unit step of
        :math:`\mathbf u` applied at :math:`k`, the input held at ``u_op``
        before) and the local :class:`~fuzzymbc.dynamic.ARXModel` or ``None``.

        The generic implementation differentiates :meth:`forecast` numerically
        (a Taylor linearization along the free response); the model classes
        override it with their analytic local models.
        """
        u_op = np.atleast_1d(np.asarray(u_op, float))
        m = u_op.size
        kw = {} if d is None else {"d": d}
        base = np.asarray(self.forecast(y_hist, u_hist, np.tile(u_op, (H, 1)), **kw), float).reshape(H, -1)
        S = np.zeros((H, base.shape[1], m))
        for j in range(m):
            du = np.zeros(m)
            du[j] = h
            pert = np.asarray(self.forecast(y_hist, u_hist, np.tile(u_op + du, (H, 1)), **kw), float).reshape(H, -1)
            S[:, :, j] = (pert - base) / h
        return S, None
