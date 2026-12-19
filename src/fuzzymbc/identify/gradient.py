# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Gradient-based training of TSK fuzzy models: MBGD-RDA (Wu, Yuan, Huang & Tan 2020).

All parameters of a first-order TSK model with Gaussian antecedents
(centers :math:`c_{ij}`, spreads :math:`\sigma_{ij}`, consequents
:math:`\boldsymbol\theta_i`) are trained by mini-batch gradient descent with
three ingredients that make the training reliable:

* **R**\ egularization: :math:`\ell_2` penalty on the consequent slopes;
* **D**\ ropRule: every rule is switched off with probability :math:`p` in
  each mini-batch (a fuzzy analogue of dropout);
* **A**\ daBound: Adam with learning-rate bounds converging to SGD.

The gradients are analytic (no deep-learning framework is needed):

.. math::
    \frac{\partial\hat y}{\partial\boldsymbol\theta_i}=\bar f_i\,\mathbf x_e,\quad
    \frac{\partial\hat y}{\partial c_{ij}}=(\hat y_i-\hat y)\bar f_i\frac{x_j-c_{ij}}{\sigma_{ij}^2},\quad
    \frac{\partial\hat y}{\partial\sigma_{ij}}=(\hat y_i-\hat y)\bar f_i\frac{(x_j-c_{ij})^2}{\sigma_{ij}^3}.

Reference: D. Wu, Y. Yuan, J. Huang, Y. Tan, "Optimize TSK fuzzy systems for
regression problems: Minibatch gradient descent with regularization,
DropRule, and AdaBound (MBGD-RDA)", *IEEE Trans. Fuzzy Systems* 28(5)
(2020) 1003–1015, doi:10.1109/TFUZZ.2019.2958559.

The trained model is a :class:`~fuzzymbc.ts.TSModel` (global
interpretation: the rules are trained for prediction, not as local models).
"""

from __future__ import annotations

import numpy as np

from ..membership import GaussianAntecedent
from ..ts import TSModel

__all__ = ["GradientTSK"]


class GradientTSK(TSModel):
    """First-order TSK model trained by MBGD-RDA.

    Parameters
    ----------
    n_rules : int, default=5
    epochs : int, default=300
    batch_size : int, default=64
    learning_rate : float, default=0.01
    l2 : float, default=0.05
        Weight of the :math:`\\ell_2` penalty on the consequent slopes.
    drop_rule : float, default=0.5
        Probability of dropping a rule in a mini-batch.
    final_lr : float, default=0.1
        AdaBound's limiting SGD learning rate (``None``: plain Adam).
    init : {"kmeans", "grid"}
        Initialization of the centers (spreads from the cluster scatter).
    random_state : int, optional
    """

    def __init__(self, n_rules=5, epochs=300, batch_size=64, learning_rate=0.01, l2=0.05, drop_rule=0.5,
                 final_lr=0.1, init="kmeans", random_state=None, feature_names=None):
        super().__init__(order=1, estimation="global", feature_names=feature_names, n_rules=n_rules,
                         random_state=random_state)
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.l2 = l2
        self.drop_rule = drop_rule
        self.final_lr = final_lr
        self.init = init

    def _forward(self, X, C, S, Th, mask=None):
        d = (X[:, None, :] - C[None]) / S[None]
        f = np.exp(-0.5 * np.sum(d**2, axis=2))
        if mask is not None:
            f = f * mask[None]
        s = f.sum(axis=1, keepdims=True) + 1e-300
        fb = f / s
        Xe = np.column_stack([X, np.ones(len(X))])
        yl = Xe @ Th.T
        return fb, yl, (fb * yl).sum(axis=1), Xe, d

    def fit(self, X, y):
        X = np.atleast_2d(np.asarray(X, float))
        y = np.asarray(y, float).ravel()
        rng = np.random.default_rng(self.random_state)
        N, n = X.shape
        self.n_features_in_ = n
        self.antecedent_features_ = self.consequent_features_ = np.arange(n)
        self.input_min_, self.input_max_ = X.min(axis=0), X.max(axis=0)
        c = self.n_rules
        if self.init == "kmeans":
            from sklearn.cluster import KMeans

            km = KMeans(c, n_init=5, random_state=self.random_state).fit(X)
            C = km.cluster_centers_.copy()
            S = np.array([X[km.labels_ == i].std(axis=0) if np.sum(km.labels_ == i) > 1 else X.std(axis=0)
                          for i in range(c)])
        else:
            C = X[rng.choice(N, c, replace=False)].copy()
            S = np.tile(X.std(axis=0), (c, 1))
        S = np.maximum(S, 1e-3 * (X.std(axis=0) + 1e-12))
        Th = np.zeros((c, n + 1))
        Th[:, -1] = y.mean()
        params = [C, S, Th]
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        b1, b2, eps = 0.9, 0.999, 1e-8
        t = 0
        self.loss_history_ = []
        bs = min(self.batch_size, N)
        for _ in range(self.epochs):
            perm = rng.permutation(N)
            for start in range(0, N, bs):
                idx = perm[start:start + bs]
                Xb, yb = X[idx], y[idx]
                mask = (rng.random(c) >= self.drop_rule).astype(float) if self.drop_rule > 0 else None
                if mask is not None and mask.sum() == 0:
                    mask[rng.integers(c)] = 1.0
                fb, yl, yh, Xe, d = self._forward(Xb, C, S, Th, mask)
                e = yh - yb                                     # dL/dyh (L = mean e^2 / 2)
                gTh = (e[:, None] * fb).T @ Xe / len(idx)
                gTh[:, :-1] += self.l2 * Th[:, :-1]
                common = e[:, None] * fb * (yl - yh[:, None])    # (B, c)
                gC = np.einsum("bc,bcj->cj", common, d / S[None]) / len(idx)
                gS = np.einsum("bc,bcj->cj", common, d**2 / S[None]) / len(idx)
                grads = [gC, gS, gTh]
                t += 1
                for k, (p, g) in enumerate(zip(params, grads)):
                    m[k] = b1 * m[k] + (1 - b1) * g
                    v[k] = b2 * v[k] + (1 - b2) * g * g
                    mh = m[k] / (1 - b1**t)
                    vh = v[k] / (1 - b2**t)
                    step = self.learning_rate / (np.sqrt(vh) + eps)
                    if self.final_lr is not None:      # AdaBound clipping of the per-parameter step
                        lo = self.final_lr * (1 - 1 / (1e-3 * t + 1))
                        hi = self.final_lr * (1 + 1 / (1e-3 * t))
                        step = np.clip(step, lo, hi)
                    p -= step * mh
                S[:] = np.maximum(S, 1e-6)
            _, _, yh, _, _ = self._forward(X, C, S, Th)
            self.loss_history_.append(float(np.mean((yh - y) ** 2)))
        self.antecedent_ = GaussianAntecedent(C, S)
        self.n_rules_ = c
        self.theta_ = Th[:, :, None].copy()
        self.n_outputs_ = 1
        self._single_output = True
        self.interpretation_ = "global"
        return self
