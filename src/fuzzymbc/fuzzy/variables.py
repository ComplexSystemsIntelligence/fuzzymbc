# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Linguistic variables (book Section 2.2).

A linguistic variable is a quantity (``"temperature"``) together with the
linguistic terms that describe its values (``"low"``, ``"medium"``,
``"high"``), each term being a fuzzy set on the universe of the variable. The
collection of the terms is the *fuzzy partition* of the variable. In a Ruspini
partition the memberships of every value sum to one, which makes the rules of
a Takagi–Sugeno model interpolate between their consequents.
"""

from __future__ import annotations

import numpy as np

from .sets import Gaussian, MembershipFunction, Trapezoidal, Triangular

__all__ = ["LinguisticVariable", "default_labels"]


def default_labels(n: int) -> list:
    """Default linguistic labels for ``n`` ordered terms."""
    named = {1: ["any"], 2: ["low", "high"], 3: ["small", "medium", "large"],
             4: ["very small", "small", "large", "very large"],
             5: ["very small", "small", "medium", "large", "very large"],
             7: ["negative big", "negative medium", "negative small", "zero", "positive small",
                 "positive medium", "positive big"]}
    return list(named.get(n, [f"A{j + 1}" for j in range(n)]))


class LinguisticVariable:
    """A variable and its linguistic terms.

    Parameters
    ----------
    name : str
        Name of the variable (``"pH"``, ``"u(k-1)"``).
    terms : sequence of MembershipFunction or dict {label: MembershipFunction}
        The fuzzy sets of the terms, ordered from small to large values.
    universe : (float, float), optional
        Range of the variable; used for plots and for the output universe of
        Mamdani models (default: the hull of the supports, finite part).
    unit : str, optional

    Examples
    --------
    >>> T = LinguisticVariable.ruspini("T", [20, 40, 60], labels=["cold", "warm", "hot"], unit="°C")
    >>> T.labels
    ['cold', 'warm', 'hot']
    >>> np.round(T.membership([30.0]), 2).tolist()
    [[0.5, 0.5, 0.0]]
    >>> T["hot"]
    Trapezoidal(a=40, b=60, c=inf, d=inf, label='hot')
    """

    def __init__(self, name: str, terms, universe=None, unit: str = ""):
        if isinstance(terms, dict):
            sets = []
            for lab, mf in terms.items():
                mf.label = lab
                sets.append(mf)
        else:
            sets = list(terms)
            labels = default_labels(len(sets))
            for j, mf in enumerate(sets):
                if not isinstance(mf, MembershipFunction):
                    raise TypeError("terms must be MembershipFunction objects")
                if not mf.label:
                    mf.label = labels[j]
        if len({mf.label for mf in sets}) != len(sets):
            raise ValueError("term labels must be unique")
        self.name = name
        self.terms = sets
        self.unit = unit
        self.universe = tuple(universe) if universe is not None else self._hull()

    def _hull(self):
        lo = [m.support[0] for m in self.terms if np.isfinite(m.support[0])]
        hi = [m.support[1] for m in self.terms if np.isfinite(m.support[1])]
        peaks = [m.peak for m in self.terms]
        lo = min(lo + peaks) if (lo or peaks) else 0.0
        hi = max(hi + peaks) if (hi or peaks) else 1.0
        return (float(lo), float(hi))

    # --- factories ----------------------------------------------------------
    @classmethod
    def ruspini(cls, name: str, peaks, labels=None, shoulders: bool = True, unit: str = "", universe=None):
        r"""Triangular Ruspini partition with the given peaks (cores).

        Neighbouring triangles cross at 0.5 and the memberships sum to one on
        ``[peaks[0], peaks[-1]]``. With ``shoulders=True`` the first and the
        last term are open shoulders, so the model saturates instead of
        extrapolating its outermost rules.
        """
        p = np.asarray(peaks, float)
        if p.ndim != 1 or p.size < 2 or np.any(np.diff(p) <= 0):
            raise ValueError("peaks must be a strictly increasing sequence of at least two values")
        n = p.size
        labels = list(labels) if labels is not None else default_labels(n)
        ext = np.concatenate([[p[0] - (p[1] - p[0])], p, [p[-1] + (p[-1] - p[-2])]])
        terms = []
        for j in range(n):
            a, b, d = ext[j], ext[j + 1], ext[j + 2]
            if shoulders and j == 0:
                terms.append(Trapezoidal(-np.inf, -np.inf, b, d, label=labels[j]))
            elif shoulders and j == n - 1:
                terms.append(Trapezoidal(a, b, np.inf, np.inf, label=labels[j]))
            else:
                terms.append(Triangular(a, b, d, label=labels[j]))
        return cls(name, terms, universe=universe or (float(p[0]), float(p[-1])), unit=unit)

    @classmethod
    def uniform(cls, name: str, lo: float, hi: float, n: int, **kw):
        """Ruspini partition with ``n`` equidistant peaks on ``[lo, hi]``."""
        return cls.ruspini(name, np.linspace(lo, hi, n), **kw)

    @classmethod
    def gaussian(cls, name: str, centers, sigmas, labels=None, unit: str = "", universe=None):
        """Partition of Gaussian terms."""
        c = np.ravel(centers).astype(float)
        s = np.broadcast_to(np.ravel(sigmas), c.shape).astype(float)
        labels = list(labels) if labels is not None else default_labels(c.size)
        terms = [Gaussian(ci, si, label=lab) for ci, si, lab in zip(c, s, labels, strict=True)]
        return cls(name, terms, unit=unit,
                   universe=universe or (float(c.min() - 2 * s.max()), float(c.max() + 2 * s.max())))

    # --- access -------------------------------------------------------------
    def __len__(self):
        return len(self.terms)

    def __iter__(self):
        return iter(self.terms)

    def __getitem__(self, key):
        if isinstance(key, str):
            return self.terms[self.index(key)]
        return self.terms[key]

    def index(self, label: str) -> int:
        for j, m in enumerate(self.terms):
            if m.label == label:
                return j
        raise KeyError(f"{self.name!r} has no term {label!r}; terms: {self.labels}")

    @property
    def labels(self) -> list:
        return [m.label for m in self.terms]

    @property
    def peaks(self) -> np.ndarray:
        """Representative values (centers of the cores) of the terms."""
        return np.array([m.peak for m in self.terms])

    def __repr__(self):
        return f"LinguisticVariable({self.name!r}, terms={self.labels})"

    # --- evaluation ---------------------------------------------------------
    def membership(self, x) -> np.ndarray:
        """Memberships of the values ``x`` in all terms, shape ``(N, n_terms)``."""
        x = np.atleast_1d(np.asarray(x, float))
        return np.column_stack([m(x) for m in self.terms])

    def membership_derivative(self, x) -> np.ndarray:
        x = np.atleast_1d(np.asarray(x, float))
        return np.column_stack([m.derivative(x) for m in self.terms])

    def fuzzify(self, x: float) -> dict:
        """Memberships of one value by label: ``{"low": 0.3, "medium": 0.7, ...}``."""
        mu = self.membership([x])[0]
        return {lab: float(v) for lab, v in zip(self.labels, mu, strict=True)}

    def is_ruspini(self, n: int = 2001, tol: float = 1e-9) -> bool:
        """Whether the memberships sum to one on the universe (partition of unity)."""
        x = np.linspace(*self.universe, n)
        return bool(np.all(np.abs(self.membership(x).sum(axis=1) - 1) < tol))

    def plot(self, ax=None, xlim=None, colors=None, fill: bool = True):
        """Plot all terms of the variable."""
        import matplotlib.pyplot as plt

        ax = ax or plt.gca()
        lo, hi = xlim or self.universe
        span = hi - lo
        x = np.linspace(lo - 0.05 * span, hi + 0.05 * span, 801)
        for j, m in enumerate(self.terms):
            kw = {} if colors is None else {"color": colors[j % len(colors)]}
            line, = ax.plot(x, m(x), lw=1.4, **kw)
            if fill:
                ax.fill_between(x, m(x), alpha=0.12, color=line.get_color())
            ax.text(m.peak if np.isfinite(m.peak) else x[-1], 1.04, m.label, ha="center", va="bottom", fontsize=8,
                    color=line.get_color())
        ax.set_ylim(0, 1.18)
        ax.set_xlabel(f"{self.name} [{self.unit}]" if self.unit else self.name)
        ax.set_ylabel(r"$\mu$")
        return ax

    # --- compatibility with the antecedent classes ----------------------------
    @property
    def sets(self):
        return self.terms

    @property
    def cores(self) -> np.ndarray:
        return self.peaks
