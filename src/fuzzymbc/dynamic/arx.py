# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Affine (local) ARX models and their state-space realization (book Section 3.2.3).

Convention (shared with :func:`fuzzyclust.preprocessing.make_regressors`):

.. math::
    \mathbf{y}(k)=\sum_{i=1}^{n_a}\mathbf{A}_i\,\mathbf{y}(k-i)
    +\sum_{j=0}^{n_b-1}\mathbf{B}_j\,\mathbf{u}(k-n_k-j)+\mathbf{c},

with :math:`n_k\ge1` the dead time in samples (the book writes
:math:`y(k+1)=f(\dots,u(k-n_d),\dots)`, so :math:`n_d=n_k-1`).

The state-space realization used by the predictive controllers is

.. math::
    \mathbf{x}(k)=[\mathbf{y}(k)^T,\dots,\mathbf{y}(k-n_a+1)^T,
    \mathbf{u}(k-1)^T,\dots,\mathbf{u}(k-m)^T]^T,\quad m=n_k+n_b-2,

so that :math:`\mathbf{x}(k+1)=\mathbf{F}\mathbf{x}(k)+\mathbf{G}\mathbf{u}(k)+\mathbf{f}`,
:math:`\mathbf{y}(k)=\mathbf{H}\mathbf{x}(k)`: every state is a measured
quantity, no observer is needed.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .base import DynamicModel

__all__ = ["ARXModel", "make_regressors", "regressor_names"]


def make_regressors(y, u, na: int, nb: int, nk: int = 1):
    r"""Regressor matrix of a NARX model.

    Row :math:`k` holds :math:`[\mathbf{y}(k-1)^T,\dots,\mathbf{y}(k-n_a)^T,
    \mathbf{u}(k-n_k)^T,\dots,\mathbf{u}(k-n_k-n_b+1)^T]` and the target is
    :math:`\mathbf{y}(k)`, for :math:`k=\ell,\dots,T-1`, :math:`\ell=\max(n_a,n_k+n_b-1)`.

    Returns
    -------
    Phi : (T - lag, na*q + nb*m) array
    target : (T - lag, q) array
    lag : int
    """
    Y = np.asarray(y, float)
    Y = Y[:, None] if Y.ndim == 1 else Y
    U = None if u is None else np.asarray(u, float)
    if U is not None and U.ndim == 1:
        U = U[:, None]
    lag = max(na, nk + nb - 1 if (U is not None and nb > 0) else 0)
    T = Y.shape[0]
    cols = [Y[lag - i:T - i] for i in range(1, na + 1)]
    if U is not None:
        cols += [U[lag - j:T - j] for j in range(nk, nk + nb)]
    Phi = np.hstack(cols) if cols else np.zeros((T - lag, 0))
    return Phi, Y[lag:], lag


def regressor_names(na: int, nb: int, nk: int = 1, n_outputs: int = 1, n_inputs: int = 1,
                    output_names=None, input_names=None):
    """Names of the regressors in the order of :func:`make_regressors`, e.g. ``"y(k-1)"``."""
    yn = output_names or (["y"] if n_outputs == 1 else [f"y{o + 1}" for o in range(n_outputs)])
    un = input_names or (["u"] if n_inputs == 1 else [f"u{o + 1}" for o in range(n_inputs)])
    out = [f"{nm}(k-{i})" for i in range(1, na + 1) for nm in yn]
    out += [f"{nm}(k-{j})" if j else f"{nm}(k)" for j in range(nk, nk + nb) for nm in un]
    return out


@dataclass
class ARXModel(DynamicModel):
    r"""Affine MIMO ARX model (a local linear model of a fuzzy model).

    Attributes
    ----------
    A : (na, q, q) array
    B : (nb, q, m) array
    c : (q,) array
    nk : int
        Dead time (samples).
    """

    A: np.ndarray
    B: np.ndarray
    c: np.ndarray
    nk: int = 1

    def __post_init__(self):
        self.A = np.asarray(self.A, float)
        self.B = np.asarray(self.B, float)
        if self.A.ndim == 1:
            self.A = self.A[:, None, None]
        if self.B.ndim == 1:
            self.B = self.B[:, None, None]
        self.c = np.atleast_1d(np.asarray(self.c, float))

    @property
    def na(self):
        return self.A.shape[0]

    @property
    def nb(self):
        return self.B.shape[0]

    @property
    def n_outputs(self):
        return self.A.shape[1] if self.na else self.B.shape[1]

    @property
    def n_inputs(self):
        return self.B.shape[2]

    @classmethod
    def from_regression(cls, J, d, na: int, nb: int, nk: int, n_outputs: int, n_inputs: int):
        """Build from the Jacobian ``J`` (q × regressors) and offset ``d`` of a linearized NARX model."""
        q, m = n_outputs, n_inputs
        J = np.asarray(J, float).reshape(q, na * q + nb * m)
        A = np.stack([J[:, i * q:(i + 1) * q] for i in range(na)]) if na else np.zeros((0, q, q))
        B = np.stack([J[:, na * q + j * m:na * q + (j + 1) * m] for j in range(nb)])
        return cls(A, B, d, nk)

    @property
    def n_past_inputs(self):
        return max(self.nk + self.nb - 2, 0)

    def to_ss(self):
        r"""State-space matrices ``(F, G, H, f)`` of the realization described in the module docstring."""
        if self.nk < 1:
            raise ValueError("a state-space realization needs nk >= 1")
        q, m, na, mu = self.n_outputs, self.n_inputs, max(self.na, 1), self.n_past_inputs
        nx = na * q + mu * m
        F = np.zeros((nx, nx))
        G = np.zeros((nx, m))
        f = np.zeros(nx)
        for i in range(self.na):
            F[:q, i * q:(i + 1) * q] = self.A[i]
        for j in range(self.nb):
            lag = self.nk + j - 1          # u(k - lag) enters y(k+1)
            if lag == 0:
                G[:q] += self.B[j]
            else:
                s = na * q + (lag - 1) * m
                F[:q, s:s + m] += self.B[j]
        f[:q] = self.c
        for i in range(1, na):            # shift outputs
            F[i * q:(i + 1) * q, (i - 1) * q:i * q] = np.eye(q)
        if mu:
            G[na * q:na * q + m] = np.eye(m)
            for j in range(1, mu):
                s = na * q + j * m
                F[s:s + m, s - m:s] = np.eye(m)
        H = np.zeros((q, nx))
        H[:, :q] = np.eye(q)
        return F, G, H, f

    def state(self, y_past, u_past):
        """State vector from past outputs ``y(k), y(k-1), ...`` and inputs ``u(k-1), u(k-2), ...`` (newest first)."""
        q, m = self.n_outputs, self.n_inputs
        y_past = np.asarray(y_past, float).reshape(-1, q)
        u_past = np.asarray(u_past, float).reshape(-1, m)
        na = max(self.na, 1)
        parts = [y_past[:na].ravel()]
        if self.n_past_inputs:
            parts.append(u_past[:self.n_past_inputs].ravel())
        return np.concatenate(parts)

    def to_control(self, dt=1.0):
        """The linear part as a :class:`control.StateSpace` (the offset ``f`` is dropped)."""
        import control

        F, G, H, _ = self.to_ss()
        return control.ss(F, G, H, np.zeros((H.shape[0], G.shape[1])), dt)

    @property
    def dcgain(self):
        r"""Static gain :math:`(\mathbf I-\sum\mathbf A_i)^{-1}\sum\mathbf B_j`, shape ``(q, m)``."""
        q = self.n_outputs
        Asum = self.A.sum(axis=0) if self.na else np.zeros((q, q))
        return np.linalg.solve(np.eye(q) - Asum, self.B.sum(axis=0))

    def steady_state(self, us):
        """Equilibrium output for a constant input ``us``."""
        q = self.n_outputs
        Asum = self.A.sum(axis=0) if self.na else np.zeros((q, q))
        rhs = self.B.sum(axis=0) @ np.atleast_1d(us) + self.c
        return np.linalg.solve(np.eye(q) - Asum, rhs)

    @property
    def poles(self):
        F = self.to_ss()[0]
        q = self.n_outputs
        na = max(self.na, 1)
        return np.linalg.eigvals(F[:na * q, :na * q])

    @property
    def is_stable(self) -> bool:
        return bool(np.all(np.abs(self.poles) < 1.0))

    def step_response(self, n: int):
        """Step-response coefficients :math:`\\mathbf S_1,\\dots,\\mathbf S_n` (offset removed), ``(n, q, m)``."""
        F, G, H, _ = self.to_ss()
        S = np.zeros((n, H.shape[0], G.shape[1]))
        x = np.zeros((F.shape[0], G.shape[1]))
        for k in range(n):
            x = F @ x + G
            S[k] = H @ x
        return S

    @property
    def n_outputs_(self):
        return self.n_outputs

    @property
    def n_inputs_(self):
        return self.n_inputs

    @property
    def lag_(self):
        return max(self.na, self.nk + self.nb - 1)

    def forecast(self, y_hist, u_hist, u_future):
        """Multi-step prediction from the histories (oldest first) over ``u_future``."""
        F, G, Hm, f = self.to_ss()
        x = self.state(np.asarray(y_hist, float)[::-1], np.asarray(u_hist, float)[::-1])
        out = []
        for u in np.asarray(u_future, float).reshape(len(u_future), -1):
            x = F @ x + G @ u + f
            out.append(Hm @ x)
        return np.array(out)

    def local_model(self, y_hist, u_hist, u_op, H: int, method: str = "taylor", d=None):
        """A linear model is its own local model."""
        return self.step_response(H), self

    def simulate(self, u, y0=None, u0=None):
        """Simulate from rest at ``y0``/``u0`` (constant initial history)."""
        U = np.asarray(u, float)
        U = U[:, None] if U.ndim == 1 else U
        q, m = self.n_outputs, self.n_inputs
        F, G, H, f = self.to_ss()
        y0 = np.zeros(q) if y0 is None else np.atleast_1d(y0)
        u0 = np.zeros(m) if u0 is None else np.atleast_1d(u0)
        x = self.state(np.tile(y0, max(self.na, 1)), np.tile(u0, max(self.n_past_inputs, 1)))
        Y = np.zeros((U.shape[0], q))
        for k in range(U.shape[0]):
            Y[k] = H @ x
            x = F @ x + G @ U[k] + f
        return Y
