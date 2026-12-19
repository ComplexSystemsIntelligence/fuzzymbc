# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Membership functions of one-dimensional fuzzy sets (book Section 2.2).

A fuzzy set :math:`A` on the universe :math:`X` is defined by its membership
function :math:`\mu_A: X\to[0,1]`. Every class of this module is a
membership function with named parameters; all of them offer

* ``mf(x)``: the membership degrees :math:`\mu_A(x)` (vectorized);
* ``mf.derivative(x)``: :math:`d\mu_A/dx` (needed by linearization);
* ``mf.params``: the parameters as a dictionary;
* ``mf.core`` and ``mf.support``: the interval where :math:`\mu_A=1` and
  where :math:`\mu_A>0`; ``mf.peak``: the most typical value (center of the
  core), used as the representative value of the set.

========================  ============================  =======================
class                     parameters                    shape
========================  ============================  =======================
:class:`Triangular`       ``a <= b <= c``               feet ``a, c``, peak ``b``
:class:`Trapezoidal`      ``a <= b <= c <= d``          feet ``a, d``, core ``[b, c]``
:class:`Gaussian`         ``center, sigma``             bell, never zero
:class:`GeneralizedBell`  ``a, b, center``              flat-topped bell
:class:`Sigmoid`          ``slope, center``             open shoulder
:class:`Singleton`        ``value``                     one point (Mamdani outputs)
========================  ============================  =======================

Infinite feet (``a = b = -inf``, ``c = d = inf``) make open shoulders: a
trapezoid with ``a = b = -inf`` is one for every ``x <= c``.
"""

from __future__ import annotations

import numpy as np

__all__ = ["MembershipFunction", "Triangular", "Trapezoidal", "Gaussian", "GeneralizedBell", "Sigmoid",
           "Singleton", "membership_function"]

_EPS = 1e-12


class MembershipFunction:
    """Base class of membership functions.

    Subclasses define ``_param_names``, :meth:`__call__` and
    :meth:`derivative`; ``label`` is the linguistic term (``"small"``).
    """

    _param_names: tuple = ()
    kind: str = ""

    def __init__(self, *args, label: str = ""):
        if len(args) != len(self._param_names):
            raise TypeError(f"{type(self).__name__} takes {len(self._param_names)} parameters "
                            f"{self._param_names}, got {len(args)}")
        self._p = tuple(float(a) for a in args)
        self.label = label
        self._check()

    def _check(self):
        pass

    # --- parameters ---------------------------------------------------------
    @property
    def params(self) -> dict:
        """Parameters by name."""
        return dict(zip(self._param_names, self._p, strict=True))

    def with_params(self, **kw) -> MembershipFunction:
        """Copy with some parameters changed."""
        p = self.params | kw
        return type(self)(*[p[n] for n in self._param_names], label=self.label)

    def __getattr__(self, name):
        if name in type(self)._param_names:
            return self._p[type(self)._param_names.index(name)]
        raise AttributeError(name)

    def __repr__(self):
        args = ", ".join(f"{k}={v:g}" for k, v in self.params.items())
        lab = f", label={self.label!r}" if self.label else ""
        return f"{type(self).__name__}({args}{lab})"

    def __eq__(self, other):
        return type(self) is type(other) and self._p == other._p and self.label == other.label

    def __hash__(self):
        return hash((type(self).__name__, self._p, self.label))

    # --- evaluation ---------------------------------------------------------
    def __call__(self, x) -> np.ndarray:  # pragma: no cover - abstract
        raise NotImplementedError

    def derivative(self, x) -> np.ndarray:
        """Derivative :math:`d\\mu/dx` (central difference unless overridden)."""
        x = np.asarray(x, float)
        h = 1e-6 * np.maximum(1.0, np.abs(x))
        return (self(x + h) - self(x - h)) / (2 * h)

    @property
    def core(self) -> tuple:
        """Interval where the membership is one."""
        raise NotImplementedError  # pragma: no cover

    @property
    def support(self) -> tuple:
        """Interval where the membership is positive."""
        raise NotImplementedError  # pragma: no cover

    @property
    def peak(self) -> float:
        """Representative value: the center of the core (the finite end of a shoulder)."""
        lo, hi = self.core
        if not np.isfinite(lo):
            return float(hi)
        if not np.isfinite(hi):
            return float(lo)
        return 0.5 * (lo + hi)

    # --- linguistic hedges and plots ----------------------------------------
    def alpha_cut(self, alpha: float, grid=None) -> tuple:
        """Interval :math:`\\{x:\\mu(x)\\ge\\alpha\\}` (numerical for non-piecewise-linear sets)."""
        lo, hi = self.support
        lo = lo if np.isfinite(lo) else self.peak - 10 * (1 + abs(self.peak))
        hi = hi if np.isfinite(hi) else self.peak + 10 * (1 + abs(self.peak))
        g = np.linspace(lo, hi, 20001) if grid is None else np.asarray(grid, float)
        inside = g[self(g) >= alpha - 1e-12]
        return (float(inside.min()), float(inside.max())) if inside.size else (np.nan, np.nan)

    def plot(self, ax=None, xlim=None, **kw):
        """Plot the membership function (matplotlib)."""
        import matplotlib.pyplot as plt

        ax = ax or plt.gca()
        if xlim is None:
            lo, hi = self.support
            span = max(1.0, (hi - lo) if np.isfinite(hi - lo) else 2.0)
            xlim = (lo if np.isfinite(lo) else self.peak - span, hi if np.isfinite(hi) else self.peak + span)
        x = np.linspace(*xlim, 501)
        ax.plot(x, self(x), label=kw.pop("label", self.label or None), **kw)
        return ax


class Trapezoidal(MembershipFunction):
    r"""Trapezoidal membership function :math:`\mathrm{trap}(x;a,b,c,d)`.

    .. math::
        \mu(x)=\max\Bigl(0,\min\Bigl(\frac{x-a}{b-a},1,\frac{d-x}{d-c}\Bigr)\Bigr).

    ``a = b`` gives a vertical left edge, ``a = b = -inf`` an open left shoulder
    (likewise on the right). The MATLAB function ``ftrapezoid`` of the first
    edition follows the same convention.

    Examples
    --------
    >>> Trapezoidal(0, 1, 2, 4)([0.0, 0.5, 1.0, 2.0, 3.5]).tolist()
    [0.0, 0.5, 1.0, 1.0, 0.25]
    >>> Trapezoidal(-np.inf, -np.inf, 0, 1)([-5.0, 0.5]).tolist()
    [1.0, 0.5]
    """

    _param_names = ("a", "b", "c", "d")
    kind = "trapezoid"

    def _check(self):
        a, b, c, d = self._p
        if not a <= b <= c <= d:
            raise ValueError("Trapezoidal requires a <= b <= c <= d")

    def __call__(self, x):
        a, b, c, d = self._p
        x = np.asarray(x, float)
        with np.errstate(invalid="ignore", divide="ignore"):
            lflat = (not np.isfinite(a)) or b - a < _EPS
            rflat = (not np.isfinite(d)) or d - c < _EPS
            left = np.ones_like(x) if lflat else (x - a) / (b - a)
            right = np.ones_like(x) if rflat else (d - x) / (d - c)
        mu = np.clip(np.minimum(left, right), 0.0, 1.0)
        if lflat and np.isfinite(a):
            mu = np.where(x < a, 0.0, mu)
        if rflat and np.isfinite(d):
            mu = np.where(x > d, 0.0, mu)
        return mu

    def derivative(self, x):
        """Exact derivative (the right derivative at the breakpoints)."""
        a, b, c, d = self._p
        x = np.asarray(x, float)
        g = np.zeros_like(x)
        if np.isfinite(a) and b - a > _EPS:
            g = np.where((x >= a) & (x < b), 1.0 / (b - a), g)
        if np.isfinite(d) and d - c > _EPS:
            g = np.where((x >= c) & (x < d), -1.0 / (d - c), g)
        return g

    @property
    def core(self):
        return (self._p[1], self._p[2])

    @property
    def support(self):
        return (self._p[0], self._p[3])


class Triangular(Trapezoidal):
    r"""Triangular membership function :math:`\mathrm{tri}(x;a,b,c)`, a trapezoid with one-point core.

    Examples
    --------
    >>> Triangular(0, 1, 2)([0.5, 1.0, 1.5]).tolist()
    [0.5, 1.0, 0.5]
    """

    _param_names = ("a", "b", "c")
    kind = "triangle"

    def __init__(self, a, b, c, label: str = ""):
        MembershipFunction.__init__(self, a, b, c, label=label)

    def _check(self):
        a, b, c = self._p
        if not a <= b <= c:
            raise ValueError("Triangular requires a <= b <= c")

    def _trap(self):
        a, b, c = self._p
        return Trapezoidal(a, b, b, c)

    def __call__(self, x):
        return self._trap()(x)

    def derivative(self, x):
        return self._trap().derivative(x)

    @property
    def core(self):
        return (self._p[1], self._p[1])

    @property
    def support(self):
        return (self._p[0], self._p[2])


class Gaussian(MembershipFunction):
    r"""Gaussian membership function :math:`\exp\bigl(-\tfrac12(x-v)^2/\sigma^2\bigr)`.

    Examples
    --------
    >>> round(float(Gaussian(0.0, 1.0)(1.0)), 4)
    0.6065
    """

    _param_names = ("center", "sigma")
    kind = "gaussian"

    def _check(self):
        if self._p[1] <= 0:
            raise ValueError("sigma must be positive")

    def __call__(self, x):
        v, s = self._p
        return np.exp(-0.5 * ((np.asarray(x, float) - v) / s) ** 2)

    def derivative(self, x):
        v, s = self._p
        x = np.asarray(x, float)
        return -(x - v) / s**2 * self(x)

    @property
    def core(self):
        return (self._p[0], self._p[0])

    @property
    def support(self):
        return (-np.inf, np.inf)


class GeneralizedBell(MembershipFunction):
    r"""Generalized bell :math:`1/(1+|(x-v)/a|^{2b})`: width ``a``, steepness ``b``, center ``v``."""

    _param_names = ("a", "b", "center")
    kind = "bell"

    def _check(self):
        if self._p[0] <= 0 or self._p[1] <= 0:
            raise ValueError("a and b must be positive")

    def __call__(self, x):
        a, b, v = self._p
        return 1.0 / (1.0 + np.abs((np.asarray(x, float) - v) / a) ** (2 * b))

    @property
    def core(self):
        return (self._p[2], self._p[2])

    @property
    def support(self):
        return (-np.inf, np.inf)


class Sigmoid(MembershipFunction):
    r"""Sigmoid :math:`1/(1+e^{-s(x-v)})`: an open right (``slope > 0``) or left (``slope < 0``) shoulder."""

    _param_names = ("slope", "center")
    kind = "sigmoid"

    def __call__(self, x):
        s, v = self._p
        return 1.0 / (1.0 + np.exp(-s * (np.asarray(x, float) - v)))

    def derivative(self, x):
        m = self(x)
        return self._p[0] * m * (1 - m)

    @property
    def core(self):
        return (np.inf, np.inf) if self._p[0] > 0 else (-np.inf, -np.inf)

    @property
    def support(self):
        return (-np.inf, np.inf)

    @property
    def peak(self):
        return float(self._p[1])


class Singleton(MembershipFunction):
    r"""Fuzzy singleton: :math:`\mu(x)=1` for :math:`x=x_0`, zero elsewhere.

    Singletons are the output terms of zero-order Takagi–Sugeno (singleton)
    models: a Mamdani model with singleton outputs and weighted-average
    defuzzification *is* a zero-order TS model.
    """

    _param_names = ("value",)
    kind = "singleton"

    def __call__(self, x):
        x = np.asarray(x, float)
        return np.where(np.abs(x - self._p[0]) < 1e-12, 1.0, 0.0)

    def derivative(self, x):
        return np.zeros_like(np.asarray(x, float))

    @property
    def core(self):
        return (self._p[0], self._p[0])

    @property
    def support(self):
        return (self._p[0], self._p[0])


_KINDS = {"triangle": Triangular, "triangular": Triangular, "trapezoid": Trapezoidal,
          "trapezoidal": Trapezoidal, "gaussian": Gaussian, "bell": GeneralizedBell,
          "sigmoid": Sigmoid, "singleton": Singleton}


def membership_function(kind: str, *params, label: str = "") -> MembershipFunction:
    """Create a membership function by name: ``membership_function("triangle", 0, 1, 2)``."""
    try:
        cls = _KINDS[kind.lower()]
    except KeyError:
        raise ValueError(f"unknown membership function {kind!r}; choose from {sorted(set(_KINDS))}") from None
    return cls(*params, label=label)
