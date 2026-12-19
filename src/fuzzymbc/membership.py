# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Membership functions, one-dimensional fuzzy partitions and rule antecedents.

Notation (book, Chapter 2): a rule base of :math:`c` rules is defined on the
antecedent (scheduling) vector :math:`\mathbf{z}\in\mathbb{R}^{n_z}`; the
degree of fulfillment of rule :math:`i` is
:math:`\beta_i(\mathbf{z})=\prod_j A_{i,j}(z_j)` and the normalized degree of
fulfillment is :math:`\bar\beta_i=\beta_i/\sum_l\beta_l`.

The classes return the *normalized* firing strengths with shape
``(n_samples, n_rules)`` and their gradients with respect to
:math:`\mathbf{z}` with shape ``(n_samples, n_rules, n_z)``; these are what
the linearization (Taylor expansion) of a fuzzy model needs.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np

__all__ = [
    "trapezoid", "trapezoid_derivative", "gaussian",
    "FuzzySet", "Partition", "Antecedent", "RuleAntecedent", "GaussianAntecedent",
]

_TINY = 1e-12


def trapezoid(x, a: float, b: float, c: float, d: float) -> np.ndarray:
    r"""Trapezoidal membership function :math:`\mathrm{trap}(x;a,b,c,d)`.

    ``a == b`` gives a left shoulder that is one for ``x >= a`` up to ``c``,
    ``c == d`` a right shoulder; the MATLAB function ``ftrapezoid`` of the
    book follows the same convention.

    Examples
    --------
    >>> trapezoid([0.0, 0.5, 1.0, 2.0, 3.5], 0, 1, 2, 4).tolist()
    [0.0, 0.5, 1.0, 1.0, 0.25]
    """
    x = np.asarray(x, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        lflat = (not np.isfinite(a)) or b - a < 1e-12
        rflat = (not np.isfinite(d)) or d - c < 1e-12
        left = np.ones_like(x) if lflat else (x - a) / (b - a)
        right = np.ones_like(x) if rflat else (d - x) / (d - c)
    mu = np.clip(np.minimum(left, right), 0.0, 1.0)
    if lflat and np.isfinite(a):
        mu = np.where(x < a, 0.0, mu)
    if rflat and np.isfinite(d):
        mu = np.where(x > d, 0.0, mu)
    return mu


def trapezoid_derivative(x, a: float, b: float, c: float, d: float) -> np.ndarray:
    """Derivative of :func:`trapezoid` (right derivative at the breakpoints)."""
    x = np.asarray(x, dtype=float)
    g = np.zeros_like(x)
    if np.isfinite(a) and b - a > 1e-12:
        g = np.where((x >= a) & (x < b), 1.0 / (b - a), g)
    if np.isfinite(d) and d - c > 1e-12:
        g = np.where((x >= c) & (x < d), -1.0 / (d - c), g)
    return g


def gaussian(x, center: float, sigma: float) -> np.ndarray:
    r"""Gaussian membership :math:`\exp(-\tfrac12(x-v)^2/\sigma^2)`."""
    x = np.asarray(x, dtype=float)
    return np.exp(-0.5 * ((x - center) / sigma) ** 2)


@dataclass
class FuzzySet:
    """A one-dimensional fuzzy set.

    Parameters
    ----------
    kind : {"trapezoid", "gaussian"}
    params : tuple
        ``(a, b, c, d)`` for trapezoids (triangles have ``b == c``),
        ``(center, sigma)`` for Gaussians.
    label : str
        Linguistic label (``"small"``, ``"medium"`` ...).
    """

    kind: str
    params: tuple
    label: str = ""

    def __call__(self, x):
        if self.kind == "trapezoid":
            return trapezoid(x, *self.params)
        if self.kind == "gaussian":
            return gaussian(x, *self.params)
        raise ValueError(f"unknown fuzzy set kind {self.kind!r}")

    def derivative(self, x):
        if self.kind == "trapezoid":
            return trapezoid_derivative(x, *self.params)
        v, s = self.params
        return -(np.asarray(x, float) - v) / s**2 * gaussian(x, v, s)

    def to_mf(self):
        """The equivalent :class:`fuzzymbc.fuzzy.MembershipFunction`."""
        from .fuzzy.sets import Gaussian, Trapezoidal

        if self.kind == "trapezoid":
            return Trapezoidal(*self.params, label=self.label)
        return Gaussian(*self.params, label=self.label)

    @property
    def core(self) -> float:
        """Center of the core (the most typical value)."""
        if self.kind == "trapezoid":
            a, b, c, d = self.params
            if not np.isfinite(a):
                return float(c)
            if not np.isfinite(d):
                return float(b)
            return 0.5 * (b + c)
        return float(self.params[0])


@dataclass
class Partition:
    """Fuzzy partition of one variable: an ordered list of :class:`FuzzySet`."""

    sets: list = field(default_factory=list)
    name: str = ""

    def __len__(self):
        return len(self.sets)

    def __getitem__(self, i):
        return self.sets[i]

    @classmethod
    def ruspini(cls, cores, name: str = "", labels=None, shoulders: bool = True):
        r"""Triangular partition of unity (Ruspini partition) with the given cores.

        Neighbouring triangles cross at 0.5 and the memberships sum to one
        everywhere inside ``[cores[0], cores[-1]]``. With ``shoulders=True``
        the first and the last set are extended to :math:`\mp\infty` (the
        model saturates instead of extrapolating its outer rules).

        Examples
        --------
        >>> p = Partition.ruspini([0.0, 1.0, 2.0])
        >>> np.round(p.membership([0.25, 1.5]), 2).tolist()
        [[0.75, 0.25, 0.0], [0.0, 0.5, 0.5]]
        """
        cores = np.asarray(cores, dtype=float)
        if np.any(np.diff(cores) <= 0):
            raise ValueError("cores must be strictly increasing")
        n = cores.size
        if labels is None:
            labels = _default_labels(n)
        sets = []
        ext = np.concatenate([[cores[0] - (cores[1] - cores[0])], cores, [cores[-1] + (cores[-1] - cores[-2])]])
        for j in range(n):
            a, b, d = ext[j], ext[j + 1], ext[j + 2]
            if shoulders and j == 0:
                sets.append(FuzzySet("trapezoid", (-np.inf, -np.inf, b, d), labels[j]))
            elif shoulders and j == n - 1:
                sets.append(FuzzySet("trapezoid", (a, b, np.inf, np.inf), labels[j]))
            else:
                sets.append(FuzzySet("trapezoid", (a, b, b, d), labels[j]))
        p = cls(sets, name)
        p._shoulders = shoulders
        return p

    @classmethod
    def uniform(cls, xmin: float, xmax: float, n: int, name: str = "", **kw):
        """Ruspini partition with ``n`` equidistant cores on ``[xmin, xmax]``."""
        return cls.ruspini(np.linspace(xmin, xmax, n), name=name, **kw)

    @classmethod
    def trapezoids(cls, params, name: str = "", labels=None):
        """Partition from a list of ``(a, b, c, d)`` tuples (MATLAB ``mf{j}`` rows)."""
        params = [tuple(float(v) for v in p) for p in params]
        labels = labels or _default_labels(len(params))
        return cls([FuzzySet("trapezoid", p, lab) for p, lab in zip(params, labels)], name)

    @classmethod
    def gaussians(cls, centers, sigmas, name: str = "", labels=None):
        centers = np.ravel(centers)
        sigmas = np.broadcast_to(np.ravel(sigmas), centers.shape)
        labels = labels or _default_labels(len(centers))
        return cls([FuzzySet("gaussian", (float(v), float(s)), lab)
                    for v, s, lab in zip(centers, sigmas, labels)], name)

    @property
    def cores(self) -> np.ndarray:
        return np.array([s.core for s in self.sets])

    def membership(self, x) -> np.ndarray:
        """Memberships of ``x`` in every set, shape ``(n, n_sets)``."""
        x = np.atleast_1d(np.asarray(x, dtype=float))
        return np.column_stack([s(x) for s in self.sets])

    def membership_derivative(self, x) -> np.ndarray:
        x = np.atleast_1d(np.asarray(x, dtype=float))
        return np.column_stack([s.derivative(x) for s in self.sets])

    def to_variable(self, name=None, universe=None):
        """The equivalent :class:`fuzzymbc.fuzzy.LinguisticVariable`."""
        from .fuzzy.variables import LinguisticVariable

        labels = [st.label for st in self.sets]
        if len(set(labels)) != len(labels):
            labels = [f"A{j + 1}" for j in range(len(self.sets))]
        terms = [st.to_mf() for st in self.sets]
        for t, lab in zip(terms, labels, strict=True):
            t.label = lab
        return LinguisticVariable(name or self.name or "z", terms, universe=universe)


def _default_labels(n: int):
    named = {2: ["low", "high"], 3: ["small", "medium", "large"],
             5: ["very small", "small", "medium", "large", "very large"]}
    return named.get(n, [f"A{j + 1}" for j in range(n)])


class Antecedent:
    """Base class of rule antecedents (the *if* parts of a rule base)."""

    n_rules: int
    n_inputs: int

    def degrees(self, Z) -> np.ndarray:  # pragma: no cover - abstract
        raise NotImplementedError

    def degrees_gradient(self, Z) -> np.ndarray:  # pragma: no cover - abstract
        raise NotImplementedError

    def firing(self, Z, normalize: bool = True) -> np.ndarray:
        r"""(Normalized) degrees of fulfillment :math:`\bar\beta_i(\mathbf{z}_k)`, shape ``(N, c)``."""
        B = self.degrees(Z)
        if not normalize:
            return B
        s = B.sum(axis=1, keepdims=True)
        out = np.divide(B, s, out=np.full_like(B, 1.0 / B.shape[1]), where=s > _TINY)
        return out

    def firing_gradient(self, Z) -> np.ndarray:
        r"""Gradient of the normalized firing strengths, shape ``(N, c, n_z)``.

        :math:`\partial\bar\beta_i/\partial z_j=(\partial\beta_i/\partial z_j
        -\bar\beta_i\sum_l\partial\beta_l/\partial z_j)/\sum_l\beta_l`.
        """
        B = self.degrees(Z)
        dB = self.degrees_gradient(Z)
        s = B.sum(axis=1)
        s = np.where(s > _TINY, s, np.inf)
        Bn = B / s[:, None]
        return (dB - Bn[:, :, None] * dB.sum(axis=1, keepdims=True)) / s[:, None, None]


class RuleAntecedent(Antecedent):
    r"""Rule base defined on one-dimensional fuzzy partitions.

    Parameters
    ----------
    partitions : list of :class:`Partition`
        One partition per antecedent variable.
    rules : (c, n_z) array_like of int, optional
        Index of the fuzzy set of each variable in each rule (0-based);
        ``-1`` means the variable does not appear in the rule ("don't care",
        the ``0`` entries of the MATLAB ``R`` matrix). ``None`` builds the full
        grid (all combinations), the first variable changing slowest.

    Examples
    --------
    >>> ant = RuleAntecedent([Partition.uniform(0, 1, 2), Partition.uniform(0, 1, 3)])
    >>> ant.n_rules, ant.firing([[0.5, 0.25]]).sum().round(12)
    (6, np.float64(1.0))
    """

    def __init__(self, partitions, rules=None):
        self.partitions = list(partitions)
        self.n_inputs = len(self.partitions)
        if rules is None:
            rules = list(itertools.product(*[range(len(p)) for p in self.partitions]))
        self.rules = np.atleast_2d(np.asarray(rules, dtype=int))
        if self.rules.shape[1] != self.n_inputs:
            raise ValueError("rules must have one column per partition")
        self.n_rules = self.rules.shape[0]

    @classmethod
    def grid(cls, Z, n_sets, names=None):
        """Ruspini grid spanning the data range (MATLAB ``gridinit``)."""
        Z = np.atleast_2d(np.asarray(Z, dtype=float))
        n_sets = np.broadcast_to(np.atleast_1d(n_sets), (Z.shape[1],))
        names = names or [f"z{j + 1}" for j in range(Z.shape[1])]
        parts = [Partition.uniform(Z[:, j].min(), Z[:, j].max(), int(n_sets[j]), name=names[j])
                 for j in range(Z.shape[1])]
        return cls(parts)

    def degrees(self, Z) -> np.ndarray:
        Z = np.atleast_2d(np.asarray(Z, dtype=float))
        mus = [p.membership(Z[:, j]) for j, p in enumerate(self.partitions)]
        B = np.ones((Z.shape[0], self.n_rules))
        for j, mu in enumerate(mus):
            idx = self.rules[:, j]
            active = idx >= 0
            B[:, active] *= mu[:, idx[active]]
        return B

    def degrees_gradient(self, Z) -> np.ndarray:
        Z = np.atleast_2d(np.asarray(Z, dtype=float))
        N = Z.shape[0]
        mus = [p.membership(Z[:, j]) for j, p in enumerate(self.partitions)]
        dmus = [p.membership_derivative(Z[:, j]) for j, p in enumerate(self.partitions)]
        G = np.zeros((N, self.n_rules, self.n_inputs))
        for j in range(self.n_inputs):
            g = np.ones((N, self.n_rules))
            for l in range(self.n_inputs):
                idx = self.rules[:, l]
                active = idx >= 0
                if l == j:
                    g[:, ~active] = 0.0
                    g[:, active] *= dmus[l][:, idx[active]]
                else:
                    g[:, active] *= mus[l][:, idx[active]]
            G[:, :, j] = g
        return G

    def rule_labels(self, names=None):
        names = names or [p.name or f"z{j + 1}" for j, p in enumerate(self.partitions)]
        out = []
        for r in self.rules:
            parts = [f"{names[j]} is {self.partitions[j][k].label}" for j, k in enumerate(r) if k >= 0]
            out.append(" and ".join(parts) if parts else "always")
        return out


class GaussianAntecedent(Antecedent):
    r"""Rules with Gaussian product antecedents, e.g. projected fuzzy clusters.

    :math:`\beta_i(\mathbf{z})=w_i\prod_j\exp(-\tfrac12(z_j-v_{ij})^2/\sigma_{ij}^2)`.
    """

    def __init__(self, centers, sigmas, weights=None):
        self.centers = np.atleast_2d(np.asarray(centers, dtype=float))
        self.sigmas = np.broadcast_to(np.asarray(sigmas, dtype=float), self.centers.shape).copy()
        self.n_rules, self.n_inputs = self.centers.shape
        self.weights = np.ones(self.n_rules) if weights is None else np.asarray(weights, float).ravel()

    def degrees(self, Z) -> np.ndarray:
        Z = np.atleast_2d(np.asarray(Z, dtype=float))
        d2 = ((Z[:, None, :] - self.centers[None]) / self.sigmas[None]) ** 2
        return self.weights[None] * np.exp(-0.5 * d2.sum(axis=2))

    def degrees_gradient(self, Z) -> np.ndarray:
        Z = np.atleast_2d(np.asarray(Z, dtype=float))
        B = self.degrees(Z)
        return -B[:, :, None] * (Z[:, None, :] - self.centers[None]) / self.sigmas[None] ** 2

    @property
    def partitions(self):
        return [Partition.gaussians(self.centers[:, j], self.sigmas[:, j], name=f"z{j + 1}",
                                    labels=[f"A{i + 1},{j + 1}" for i in range(self.n_rules)])
                for j in range(self.n_inputs)]

    def rule_labels(self, names=None):
        names = names or [f"z{j + 1}" for j in range(self.n_inputs)]
        return [" and ".join(f"{names[j]} is A{i + 1},{j + 1}" for j in range(self.n_inputs))
                for i in range(self.n_rules)]
