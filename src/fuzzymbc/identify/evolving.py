# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Evolving (online) Takagi–Sugeno models: eTS (Angelov & Filev 2004).

The rule base grows from the data stream. Each sample
:math:`\mathbf z_k=[\mathbf x_k^T\,y_k]^T` (normalized) gets a *potential*,
its Cauchy-type density with respect to all past samples,

.. math::
    P_k(\mathbf z_k)=\frac{k-1}{(k-1)(\vartheta_k+1)+\sigma_k-2\nu_k},

computed recursively (:math:`\vartheta_k=\|\mathbf z_k\|^2`,
:math:`\sigma_k=\sum_{l<k}\|\mathbf z_l\|^2`,
:math:`\nu_k=\mathbf z_k^T\sum_{l<k}\mathbf z_l`). A sample whose potential
exceeds the potential of every focal point becomes the focal point of a new
rule (or replaces a focal point that it describes well, membership
:math:`>e^{-1}`). The potentials of the focal points are updated
recursively as well. The local linear consequents are estimated by
fuzzily weighted recursive least squares (the locally optimal version of
eTS), so the model keeps the local interpretation needed by the LPV
controllers.

Reference: P.P. Angelov, D.P. Filev, "An approach to online identification
of Takagi–Sugeno fuzzy models", *IEEE Trans. SMC-B* 34(1) (2004) 484–498,
doi:10.1109/TSMCB.2003.817053.
"""

from __future__ import annotations

import numpy as np

from ..membership import GaussianAntecedent
from ..ts import TSModel

__all__ = ["EvolvingTS"]


class EvolvingTS(TSModel):
    """Evolving Takagi–Sugeno model (eTS) with locally weighted recursive least squares.

    Parameters
    ----------
    radius : float, default=0.3
        Spread of the Gaussian antecedents in the normalized input space.
    omega : float, default=1000
        Initial covariance of a new rule's consequent estimator.
    input_range : (min, max) arrays, optional
        Normalization ranges of the inputs and the output (default: the
        range of the data passed to :meth:`fit`; required by
        :meth:`partial_fit` on a fresh model).
    max_rules : int, optional
    low_potential : bool, default=True
        Also create a rule when the potential of the sample is *lower* than
        that of every focal point and the sample is not described by any
        rule (the eTS+ condition of Angelov 2010, which lets the model
        follow a drift into a new operating region before data accumulate
        there).

    Attributes
    ----------
    focal_points_ : (c, n + 1) array
        Normalized focal points in the joint input–output space.
    n_rules_history_ : list of int
        Number of rules after every sample.
    """

    def __init__(self, radius=0.3, omega=1000.0, input_range=None, max_rules=None, low_potential=True,
                 feature_names=None):
        super().__init__(order=1, estimation="local", feature_names=feature_names)
        self.radius = radius
        self.omega = omega
        self.input_range = input_range
        self.max_rules = max_rules
        self.low_potential = low_potential

    def _init(self, n, lo, hi):
        self.n_features_in_ = n
        self.antecedent_features_ = np.arange(n)
        self.consequent_features_ = np.arange(n)
        self.lo_, self.hi_ = np.asarray(lo, float), np.asarray(hi, float)
        span = self.hi_ - self.lo_
        self.span_ = np.where(span > 0, span, 1.0)
        self.k_ = 0
        self.focal_points_ = np.zeros((0, n + 1))
        self.potentials_ = np.zeros(0)
        self.thetas_ = np.zeros((0, n + 1))
        self.covs_ = np.zeros((0, n + 1, n + 1))
        self.sum_sq_ = 0.0
        self.sum_z_ = np.zeros(n + 1)
        self.z_prev_ = None
        self.n_rules_history_ = []
        self.input_min_, self.input_max_ = self.lo_[:n], self.hi_[:n]
        self.n_outputs_ = 1
        self._single_output = True
        self.interpretation_ = "local"

    def _norm(self, x, y):
        z = np.concatenate([np.atleast_1d(x), [y]])
        return (z - self.lo_) / self.span_

    def _firing_norm(self, xn):
        if len(self.focal_points_) == 0:
            return np.zeros(0)
        d2 = np.sum((xn[None] - self.focal_points_[:, :-1]) ** 2, axis=1)
        return np.exp(-4.0 * d2 / self.radius**2)

    def partial_fit(self, x, y):
        """Process one sample."""
        x = np.atleast_1d(np.asarray(x, float))
        if not hasattr(self, "k_"):
            if self.input_range is None:
                raise ValueError("input_range is needed for partial_fit on a fresh model")
            self._init(x.size, *self.input_range)
        z = self._norm(x, float(y))
        self.k_ += 1
        k = self.k_
        xe = np.concatenate([x, [1.0]])
        if k == 1:
            self._add_rule(z, xe, np.r_[np.zeros(x.size), float(y)])
            self.sum_sq_ += z @ z
            self.sum_z_ += z
            self.z_prev_ = z
            self._sync()
            return self
        # potential of the new sample
        theta_k = z @ z
        Pz = (k - 1) / ((k - 1) * (theta_k + 1) + self.sum_sq_ - 2 * z @ self.sum_z_)
        # update the potentials of the focal points
        dz = z - self.z_prev_
        d2 = dz @ dz
        P = self.potentials_
        self.potentials_ = (k - 1) * P / (k - 2 + P + P * d2) if k > 2 else P
        # consequents: weighted RLS of every rule with the current sample (prediction before update)
        lam = self._firing_norm(z[:-1])
        s = lam.sum()
        lam = lam / s if s > 0 else np.full(len(lam), 1.0 / len(lam))
        # structure update
        mu = np.exp(-4.0 * np.sum((z[None, :-1] - self.focal_points_[:, :-1]) ** 2, axis=1) / self.radius**2)
        high = np.all(Pz > self.potentials_)
        low = self.low_potential and np.all(Pz < self.potentials_) and np.all(mu < np.exp(-1.0))
        if high or low:
            close = np.flatnonzero(mu > np.exp(-1.0))
            if close.size:
                i = close[np.argmax(mu[close])]
                self.focal_points_[i] = z
                self.potentials_[i] = Pz
            elif self.max_rules is None or len(self.focal_points_) < self.max_rules:
                theta_new = lam @ self.thetas_
                self._add_rule(z, xe, theta_new, Pz)
                lam = np.r_[lam, 0.0]
        for i in range(len(self.thetas_)):
            w = lam[i] if i < len(lam) else 0.0
            if w <= 1e-12:
                continue
            C = self.covs_[i]
            Cx = C @ xe
            den = 1.0 + w * xe @ Cx
            self.thetas_[i] = self.thetas_[i] + w * Cx * (float(y) - xe @ self.thetas_[i]) / den
            self.covs_[i] = C - w * np.outer(Cx, Cx) / den
        self.sum_sq_ += theta_k
        self.sum_z_ += z
        self.z_prev_ = z
        self._sync()
        return self

    def _add_rule(self, z, xe, theta, P=1.0):
        n1 = xe.size
        self.focal_points_ = np.vstack([self.focal_points_, z])
        self.potentials_ = np.r_[self.potentials_, P]
        self.thetas_ = np.vstack([self.thetas_, theta])
        self.covs_ = np.concatenate([self.covs_, self.omega * np.eye(n1)[None]])

    def _sync(self):
        """Expose the rule base through the TSModel attributes (antecedent_, theta_)."""
        n = self.n_features_in_
        centers = self.focal_points_[:, :-1] * self.span_[:n] + self.lo_[:n]
        sigma = self.radius / np.sqrt(8.0) * self.span_[:n]
        self.antecedent_ = GaussianAntecedent(centers, np.tile(sigma, (len(centers), 1)))
        self.n_rules_ = len(centers)
        self.theta_ = self.thetas_[:, :, None].copy()
        self.n_rules_history_.append(self.n_rules_)

    def fit(self, X, y):
        X = np.atleast_2d(np.asarray(X, float))
        y = np.asarray(y, float).ravel()
        if self.input_range is None:
            lo = np.r_[X.min(axis=0), y.min()]
            hi = np.r_[X.max(axis=0), y.max()]
        else:
            lo, hi = self.input_range
        self._init(X.shape[1], lo, hi)
        for x, t in zip(X, y):
            self.partial_fit(x, t)
        return self
