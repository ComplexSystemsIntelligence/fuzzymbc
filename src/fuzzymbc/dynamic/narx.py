# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Fuzzy NARX models of dynamical systems (book Sections 3.1–3.3).

A fuzzy NARX model predicts the next output from past outputs and inputs,

.. math::
    \hat{\mathbf y}(k)=f\big(\mathbf y(k-1),\dots,\mathbf y(k-n_a),
    \mathbf u(k-n_k),\dots,\mathbf u(k-n_k-n_b+1)\big),

with :math:`f` any static fuzzy model of the package (:class:`~fuzzymbc.ts.TSModel`,
:class:`~fuzzymbc.mmf.MMFModel`) or any scikit-learn regressor. MIMO systems
use a multi-output static model, so the rules (operating regimes) are shared by
all outputs as in the MIMO TS model of the book (Section 3.3).

:class:`FuzzyNARX` adds the dynamic operations: one-step-ahead prediction,
free-run simulation, steady states, and the extraction of local affine ARX
models that the predictive controllers use.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import fsolve
from sklearn.base import BaseEstimator, RegressorMixin, clone

from .arx import ARXModel, make_regressors, regressor_names
from .base import DynamicModel

__all__ = ["FuzzyNARX"]


class FuzzyNARX(DynamicModel, RegressorMixin, BaseEstimator):
    r"""NARX model with a fuzzy (or any) static regressor.

    Parameters
    ----------
    model : estimator
        Static model mapping the regressor vector to the next output(s).
    na, nb, nk : int
        Output order, input order and dead time (:math:`n_k\ge1`).
    scheduling : sequence of str or int, optional
        Regressors used in the rule antecedents, by name (``"y(k-1)"``,
        ``"u(k-1)"``, ``"y2(k-1)"``) or index; sets ``antecedent_features``
        of the static model. Default: all regressors.
    output_names, input_names : sequence of str, optional

    Attributes
    ----------
    model_ : fitted static model
    regressor_names_ : list of str
    lag_ : int
        Number of initial samples a prediction needs.

    Examples
    --------
    >>> import numpy as np
    >>> from fuzzymbc import TSModel
    >>> rng = np.random.default_rng(0)
    >>> u = rng.uniform(0, 1, 400); y = np.zeros(400)
    >>> for k in range(1, 400): y[k] = 0.8 * y[k-1] + 0.4 * u[k-1] ** 2
    >>> m = FuzzyNARX(TSModel(n_sets=4), na=1, nb=1, scheduling=["u(k-1)"]).fit(u, y)
    >>> float(np.abs(m.simulate(u, y[:1]) - y).max()) < 0.02
    True
    """

    def __init__(self, model=None, na: int = 1, nb: int = 1, nk: int = 1, scheduling=None,
                 output_names=None, input_names=None):
        self.model = model
        self.na = na
        self.nb = nb
        self.nk = nk
        self.scheduling = scheduling
        self.output_names = output_names
        self.input_names = input_names

    # ---------------------------------------------------------------- fitting
    def _shapes(self, u, y):
        U = np.asarray(u, float)
        Y = np.asarray(y, float)
        self._single_output = Y.ndim == 1
        U = U[:, None] if U.ndim == 1 else U
        Y = Y[:, None] if Y.ndim == 1 else Y
        return U, Y

    def _scheduling_indices(self):
        if self.scheduling is None:
            return None
        idx = []
        for s in self.scheduling:
            idx.append(self.regressor_names_.index(s) if isinstance(s, str) else int(s))
        return idx

    def fit(self, u, y, **fit_params):
        """Identify the model from input ``u`` (T, m) and output ``y`` (T, q) sequences."""
        U, Y = self._shapes(u, y)
        self.n_inputs_, self.n_outputs_ = U.shape[1], Y.shape[1]
        self.regressor_names_ = regressor_names(self.na, self.nb, self.nk, self.n_outputs_, self.n_inputs_,
                                                self.output_names, self.input_names)
        Phi, T, self.lag_ = make_regressors(Y, U, self.na, self.nb, self.nk)
        from ..ts import TSModel

        model = clone(self.model) if self.model is not None else TSModel()
        params = model.get_params()
        idx = self._scheduling_indices()
        if idx is not None and "antecedent_features" in params:
            model.set_params(antecedent_features=idx)
        if "feature_names" in params and params.get("feature_names") is None:
            model.set_params(feature_names=self.regressor_names_)
        target = T[:, 0] if self._single_output else T
        model.fit(Phi, target, **fit_params)
        self.model_ = model
        self.n_features_in_ = Phi.shape[1]
        self.interpretation_ = getattr(model, "interpretation_", "global")
        self.y_min_, self.y_max_ = Y.min(axis=0), Y.max(axis=0)
        self.u_min_, self.u_max_ = U.min(axis=0), U.max(axis=0)
        return self

    @classmethod
    def from_model(cls, model, na, nb, nk=1, n_outputs=1, n_inputs=1, output_names=None, input_names=None,
                   y_range=None, u_range=None):
        """Wrap an already fitted static model (e.g. an expert rule base)."""
        m = cls(model=model, na=na, nb=nb, nk=nk, output_names=output_names, input_names=input_names)
        m.model_ = model
        m.n_inputs_, m.n_outputs_ = n_inputs, n_outputs
        m._single_output = n_outputs == 1
        m.regressor_names_ = regressor_names(na, nb, nk, n_outputs, n_inputs, output_names, input_names)
        m.lag_ = max(na, nk + nb - 1)
        m.n_features_in_ = len(m.regressor_names_)
        m.interpretation_ = getattr(model, "interpretation_", "global")
        m.y_min_, m.y_max_ = (np.full(n_outputs, -np.inf), np.full(n_outputs, np.inf)) if y_range is None else y_range
        m.u_min_, m.u_max_ = (np.full(n_inputs, -np.inf), np.full(n_inputs, np.inf)) if u_range is None else u_range
        return m

    # ------------------------------------------------------------- prediction
    def _f(self, Phi):
        out = np.asarray(self.model_.predict(np.atleast_2d(Phi)), float)
        return out.reshape(np.atleast_2d(Phi).shape[0], self.n_outputs_)

    def regressor(self, y_past, u_past):
        r"""Regressor vector from past values, newest first.

        ``y_past[0]`` is :math:`\mathbf y(k-1)` and ``u_past[0]`` is
        :math:`\mathbf u(k-1)` (when predicting :math:`\mathbf y(k)`).
        """
        q, m = self.n_outputs_, self.n_inputs_
        y_past = np.asarray(y_past, float).reshape(-1, q)
        u_past = np.asarray(u_past, float).reshape(-1, m)
        parts = [y_past[i] for i in range(self.na)]
        parts += [u_past[j - 1] for j in range(self.nk, self.nk + self.nb)]
        return np.concatenate(parts) if parts else np.zeros(0)

    def predict_next(self, y_past, u_past):
        """One-step prediction :math:`\\hat{\\mathbf y}(k)` from past values (newest first)."""
        y = self._f(self.regressor(y_past, u_past)[None])[0]
        return y[0] if self._single_output else y

    def predict(self, u, y):
        """One-step-ahead (series-parallel) prediction; the first ``lag_`` samples are copied from ``y``."""
        U, Y = self._shapes(u, y)
        Phi, _, lag = make_regressors(Y, U, self.na, self.nb, self.nk)
        out = Y.copy()
        out[lag:] = self._f(Phi)
        return out[:, 0] if self._single_output else out

    def simulate(self, u, y_init, clip: bool = False):
        """Free-run (parallel) simulation driven by ``u`` from initial outputs ``y_init`` (oldest first).

        With ``clip=True`` the simulated output is limited to the range of the
        identification data (as the book's Simulink models do).
        """
        U = np.asarray(u, float)
        U = U[:, None] if U.ndim == 1 else U
        Y0 = np.asarray(y_init, float).reshape(-1, self.n_outputs_)
        T, lag = U.shape[0], self.lag_
        Y = np.zeros((T, self.n_outputs_))
        n0 = min(Y0.shape[0], T)
        Y[:n0] = Y0[:n0]
        if n0 < lag:
            Y[n0:lag] = Y0[n0 - 1]
        for k in range(max(lag, n0), T):
            phi = self.regressor(Y[k - 1::-1][:self.na] if self.na else np.zeros((0, self.n_outputs_)),
                                 U[k - 1::-1][:self.nk + self.nb - 1])
            Y[k] = self._f(phi[None])[0]
            if clip:
                Y[k] = np.clip(Y[k], self.y_min_, self.y_max_)
        return Y[:, 0] if self._single_output else Y

    def forecast(self, y_hist, u_hist, u_future, clip: bool = False):
        r"""Free-run prediction :math:`\hat{\mathbf y}(k+1),\dots,\hat{\mathbf y}(k+H)` (the predictor of the MPC).

        Parameters
        ----------
        y_hist : (n, q) array
            Past outputs in time order, ``y_hist[-1]`` is :math:`\mathbf y(k)`.
        u_hist : (n, m) array
            Past inputs in time order, ``u_hist[-1]`` is :math:`\mathbf u(k-1)`.
        u_future : (H, m) array
            Future inputs :math:`\mathbf u(k),\dots,\mathbf u(k+H-1)`.

        Returns
        -------
        (H, q) array
        """
        q, m = self.n_outputs_, self.n_inputs_
        Yh = np.asarray(y_hist, float).reshape(-1, q)
        Uh = np.asarray(u_hist, float).reshape(-1, m)
        Uf = np.asarray(u_future, float).reshape(-1, m)
        Y = list(Yh[::-1][:max(self.na, 1)])            # newest first
        U = list(Uh[::-1][:self.nk + self.nb])          # newest first: u(k-1), u(k-2), ...
        out = np.zeros((len(Uf), q))
        for j in range(len(Uf)):
            U.insert(0, Uf[j])                          # now U[0] = u(k+j)
            # regressor() expects u_past[0] = u(time of prediction - 1) = u(k+j)
            phi = self.regressor(np.array(Y[:max(self.na, 1)]), np.array(U))
            yk = self._f(phi[None])[0]
            if clip:
                yk = np.clip(yk, self.y_min_, self.y_max_)
            out[j] = yk
            Y.insert(0, yk)
        return out

    def score(self, u, y, mode: str = "simulation"):
        """Variance accounted for (R²) of the free-run simulation or the one-step prediction."""
        U, Y = self._shapes(u, y)
        P = self.simulate(U, Y[:self.lag_]) if mode == "simulation" else self.predict(U, Y)
        P = np.asarray(P).reshape(Y.shape)
        r = Y[self.lag_:] - P[self.lag_:]
        return float(1 - np.sum(r**2) / np.sum((Y[self.lag_:] - Y[self.lag_:].mean(axis=0)) ** 2))

    # --------------------------------------------------------- linearization
    def local_arx(self, y_past, u_past, method: str = "lpv") -> ARXModel:
        r"""Local affine ARX model at the operating point given by past values (newest first).

        ``method="lpv"`` interpolates the rule consequents (local
        interpretation), ``"taylor"`` differentiates the whole model (global
        interpretation); see :meth:`fuzzymbc.ts.TSModel.linearize`.
        """
        phi = self.regressor(y_past, u_past)
        return self.local_arx_at(phi, method)

    def local_model(self, y_hist, u_hist, u_op, H: int, method: str = "lpv", d=None):
        r"""Step response and local ARX model at the current operating point (see :class:`DynamicModel`).

        The regressor is formed from the histories (oldest first) with the
        input :math:`\mathbf u(k)` held at ``u_op``.
        """
        y_past = np.asarray(y_hist, float).reshape(len(y_hist), -1)[::-1]
        u_past = np.vstack([np.atleast_1d(u_op)[None], np.asarray(u_hist, float).reshape(len(u_hist), -1)[::-1]])
        arx = self.local_arx(y_past, u_past, method=method)
        return arx.step_response(H), arx

    def local_arx_at(self, phi, method: str = "lpv") -> ARXModel:
        """Local affine ARX model at regressor vector ``phi``."""
        if hasattr(self.model_, "linearize"):
            J, d = self.model_.linearize(phi, method=method)
        else:
            J, d = _numeric_linearize(self._f, phi)
        return ARXModel.from_regression(J, d, self.na, self.nb, self.nk, self.n_outputs_, self.n_inputs_)

    def steady_state(self, us, y_guess=None):
        r"""Equilibrium output :math:`\mathbf y_s=f(\mathbf y_s,\dots,\mathbf u_s,\dots)` for a constant input."""
        us = np.atleast_1d(np.asarray(us, float))
        y0 = (0.5 * (self.y_min_ + self.y_max_) if np.all(np.isfinite(self.y_min_)) else np.zeros(self.n_outputs_)) \
            if y_guess is None else np.atleast_1d(y_guess)

        def res(ys):
            phi = self.regressor(np.tile(ys, (max(self.na, 1), 1)), np.tile(us, (self.nk + self.nb, 1)))
            return self._f(phi[None])[0] - ys

        # a stable model converges to its (stable) equilibrium when simulated with constant input;
        # this avoids the spurious roots of piecewise-linear models
        sim = self.forecast(np.tile(y0, (self.lag_ + 1, 1)), np.tile(us, (self.lag_ + 1, 1)),
                            np.tile(us, (3000, 1)))
        if np.all(np.isfinite(sim[-1])) and np.max(np.abs(sim[-1] - sim[-2])) < 1e-9 * (1 + np.max(np.abs(sim[-1]))):
            ys = sim[-1]
            if np.max(np.abs(res(ys))) < 1e-8:
                return ys[0] if self._single_output else ys
            y0 = ys
        ys, _, ier, _ = fsolve(res, y0, xtol=1e-12, full_output=True)
        if ier != 1 and np.max(np.abs(res(ys))) > 1e-8:
            from scipy.optimize import least_squares

            ys = least_squares(res, ys, xtol=1e-14, ftol=1e-14).x
        if np.max(np.abs(res(ys))) > 1e-6 * (1.0 + np.max(np.abs(ys))):
            # no fixed point (e.g. an integrating model): do not return a number that is not one
            import warnings

            warnings.warn(f"no equilibrium found for the input {us}", RuntimeWarning, stacklevel=2)
            ys = np.full_like(np.atleast_1d(ys), np.nan, dtype=float)
        return ys[0] if self._single_output else ys

    def steady_state_gain(self, us, h: float = 1e-5):
        """Static gain :math:`\\partial\\mathbf y_s/\\partial\\mathbf u_s` by central differences, ``(q, m)``."""
        us = np.atleast_1d(np.asarray(us, float))
        G = np.zeros((self.n_outputs_, self.n_inputs_))
        y0 = np.atleast_1d(self.steady_state(us))
        for j in range(self.n_inputs_):
            e = np.zeros_like(us)
            e[j] = h
            hi = np.atleast_1d(self.steady_state(us + e, y0))
            lo = np.atleast_1d(self.steady_state(us - e, y0))
            G[:, j] = (hi - lo) / (2 * h)
        return G

    def steady_state_curve(self, us_grid):
        """Steady-state characteristic over a grid of (scalar) inputs."""
        out, guess = [], None
        for us in np.atleast_1d(us_grid):
            ys = self.steady_state(us, guess)
            out.append(ys)
            guess = ys
        return np.array(out)


def _numeric_linearize(f, phi, h=1e-6):
    phi = np.asarray(phi, float)
    y0 = f(phi[None])[0]
    J = np.zeros((y0.size, phi.size))
    for j in range(phi.size):
        e = np.zeros_like(phi)
        e[j] = h
        J[:, j] = (f((phi + e)[None])[0] - f((phi - e)[None])[0]) / (2 * h)
    return J, y0 - J @ phi
