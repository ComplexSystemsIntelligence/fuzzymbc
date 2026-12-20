# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Takagi–Sugeno fuzzy models (book Sections 2.2, 2.5, 2.6, 4.2–4.4).

A (static) TS fuzzy model consists of :math:`c` rules

.. math::
    R_i:\ \text{If } z_1 \text{ is } A_{i,1} \text{ and } \dots \text{ and } z_{n_z}
    \text{ is } A_{i,n_z} \text{ then } \hat y_i=\mathbf{a}_i^T\mathbf{x}+b_i ,

where :math:`\mathbf{z}` (antecedent or *scheduling* variables) is a subset
of the inputs :math:`\mathbf{x}`. The output is the fuzzy mean
:math:`\hat y=\sum_i\bar\beta_i(\mathbf{z})(\mathbf{a}_i^T\mathbf{x}+b_i)`.
Zero-order models have constant consequents (:math:`\mathbf{a}_i=\mathbf 0`).

:class:`TSModel` is a scikit-learn regressor; in addition it offers what
model-based control needs: local models, the Jacobian under the two
interpretations of the book (Taylor expansion vs. LPV interpolation of local
models), linearization at an operating point and numerical inversion.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.utils.validation import check_is_fitted

from .identify.consequents import LinearConstraints, estimate_consequents
from .membership import Antecedent, GaussianAntecedent, RuleAntecedent

__all__ = ["TSModel", "FuzzyModelMixin"]

_CLUSTER_ENGINES = {"mgg": "gaussian_axis_parallel", "gg": "gg_projected", "gk": "gk_projected"}


class FuzzyModelMixin:
    """Methods shared by all static fuzzy models of the package (linearization, inversion)."""

    interpretation_: str

    def linearize(self, x0, method: str = "taylor"):
        r"""Affine approximation :math:`\hat y\approx\mathbf{J}\mathbf{x}+\mathbf{d}` around ``x0``.

        Parameters
        ----------
        x0 : (n,) array_like
            Operating point.
        method : {"taylor", "lpv"}
            ``"taylor"``: first-order Taylor expansion of the whole model (the
            global interpretation, exact gradient). ``"lpv"``: the
            interpolation of the local models frozen at ``x0``,
            :math:`\mathbf J=\sum_i\bar\beta_i(\mathbf z_0)\mathbf{a}_i`,
            :math:`\mathbf d=\sum_i\bar\beta_i(\mathbf z_0)b_i` (the local, LPV
            interpretation; meaningful for locally estimated consequents only).

        Returns
        -------
        J : (q, n) array, d : (q,) array
        """
        x0 = np.atleast_2d(np.asarray(x0, float))
        J = self.jacobian(x0, method=method)[0]
        if method == "lpv":
            d = self._lpv_offset(x0)[0]
        else:
            d = np.atleast_1d(self._predict2d(x0)[0]) - J @ x0[0]
        return J, d

    def invert(self, target, x, index: int, bounds=None, n_grid: int = 400, prefer=None):
        r"""Solve :math:`\hat y(\mathbf{x})=y^*` for the input ``x[index]`` (book Section 2.5).

        The other inputs are fixed at the values in ``x``. The scalar
        equation is bracketed on a grid and refined by Brent's method; when
        several solutions exist (non-monotonic model) the one closest to
        ``prefer`` (default: the current value ``x[index]``) is returned.
        When the target is out of reach the bound with the smallest error is
        returned and ``ok`` is ``False``.

        Returns
        -------
        value : float, ok : bool
        """
        x = np.asarray(x, float).ravel().copy()
        lo, hi = self._input_bounds(index) if bounds is None else bounds
        grid = np.linspace(lo, hi, n_grid)
        X = np.repeat(x[None], n_grid, axis=0)
        X[:, index] = grid
        r = np.atleast_2d(self._predict2d(X))[:, 0] - float(target)
        prefer = x[index] if prefer is None else prefer
        roots = []
        exact = np.flatnonzero(r == 0)
        roots.extend(grid[exact].tolist())
        sign = np.flatnonzero(np.sign(r[:-1]) * np.sign(r[1:]) < 0)

        def g(v):
            xx = x.copy()
            xx[index] = v
            return float(np.atleast_2d(self._predict2d(xx[None]))[0, 0] - target)

        for k in sign:
            roots.append(brentq(g, grid[k], grid[k + 1], xtol=1e-12))
        if not roots:
            # touching roots (no sign change, e.g. a kink or a tangent): refine the local minima of |r|
            from scipy.optimize import minimize_scalar

            a = np.abs(r)
            scale = 1e-9 * (1.0 + abs(float(target)) + float(np.max(a)))
            for k in np.flatnonzero((a[1:-1] <= a[:-2]) & (a[1:-1] <= a[2:])) + 1:
                sol = minimize_scalar(lambda v: abs(g(v)), bounds=(grid[k - 1], grid[k + 1]),
                                      method="bounded", options={"xatol": 1e-13})
                if abs(g(sol.x)) <= scale:
                    roots.append(float(sol.x))
        if roots:
            roots = np.array(roots)
            return float(roots[np.argmin(np.abs(roots - prefer))]), True
        k = int(np.argmin(np.abs(r)))
        return float(grid[k]), False

    def _input_bounds(self, index):
        return float(self.input_min_[index]), float(self.input_max_[index])


class TSModel(FuzzyModelMixin, RegressorMixin, BaseEstimator):
    r"""Takagi–Sugeno fuzzy model (zero- or first-order, MISO or MIMO).

    Parameters
    ----------
    antecedent : None, {"grid", "mgg", "gg", "gk"} or Antecedent, default=None
        How the rule antecedents are obtained.
        ``None``/``"grid"``: Ruspini grid of triangular sets spanning the data
        (``n_sets`` per antecedent variable, MATLAB ``gridinit``);
        ``"mgg"``, ``"gg"``, ``"gk"``: product-space fuzzy clustering with
        ``n_rules`` clusters via :class:`fuzzyclust.models.TakagiSugeno`
        (modified Gath–Geva, Gath–Geva or Gustafson–Kessel; Abonyi, Babuška &
        Szeifert 2002); an :class:`~fuzzymbc.membership.Antecedent` instance is
        used as given (expert rule base).
    n_sets : int or sequence of int, default=3
        Fuzzy sets per antecedent variable of a grid.
    n_rules : int, default=3
        Number of clusters (rules) of the clustering antecedents.
    antecedent_features, consequent_features : sequence of int, optional
        Columns of ``X`` in the antecedents (scheduling variables) and in the
        consequents. Default: all columns.
    order : {0, 1}, default=1
        Order of the consequents.
    estimation : {"local", "global", "combined"}, default="local"
        Objective of the consequent estimation (see
        :mod:`fuzzymbc.identify.consequents`). Sets ``interpretation_``.
    local_weight : float, default=0.5
        Weight of the local objective in ``"combined"`` estimation.
    constraints : LinearConstraints or callable, optional
        Constraints on the rule-major parameter vector of each output; a
        callable receives the model (with antecedents fitted) and returns them.
    ridge : float, default=1e-9
        Tikhonov regularization of the consequent estimation.
    feature_names : sequence of str, optional
        Names used in rule descriptions.
    random_state : int, optional
        Seed of the clustering antecedents.

    Attributes
    ----------
    antecedent_ : Antecedent
    theta_ : ndarray of shape (n_rules, n_consequent + 1, n_outputs)
        Rule consequents :math:`[\mathbf{a}_i^T\ b_i]^T`.
    interpretation_ : {"local", "global"}
        Whether the rules may be read one by one as local linear models.
    n_rules_, n_outputs_, n_features_in_ : int

    Examples
    --------
    >>> import numpy as np
    >>> X = np.linspace(-1, 1, 101)[:, None]
    >>> y = X[:, 0] ** 2
    >>> m = TSModel(n_sets=5).fit(X, y)
    >>> float(np.abs(m.predict(X) - y).max()) < 0.05
    True
    >>> J, d = m.linearize([0.5], method="lpv")      # local slope at 0.5
    >>> round(float(J[0, 0]), 2)
    1.0
    """

    def __init__(self, antecedent=None, n_sets=3, n_rules=3, antecedent_features=None,
                 consequent_features=None, order=1, estimation="local", local_weight=0.5,
                 constraints=None, ridge=1e-9, feature_names=None, random_state=None):
        self.antecedent = antecedent
        self.n_sets = n_sets
        self.n_rules = n_rules
        self.antecedent_features = antecedent_features
        self.consequent_features = consequent_features
        self.order = order
        self.estimation = estimation
        self.local_weight = local_weight
        self.constraints = constraints
        self.ridge = ridge
        self.feature_names = feature_names
        self.random_state = random_state

    # ------------------------------------------------------------------ helpers
    def _features(self, n):
        a = np.arange(n) if self.antecedent_features is None else np.asarray(self.antecedent_features, int)
        c = np.arange(n) if self.consequent_features is None else np.asarray(self.consequent_features, int)
        return a, c

    def _extend(self, X):
        if self.order == 0:
            return np.ones((X.shape[0], 1))
        return np.column_stack([X[:, self.consequent_features_], np.ones(X.shape[0])])

    def _names(self):
        if self.feature_names is not None:
            return list(self.feature_names)
        return [f"x{j + 1}" for j in range(self.n_features_in_)]

    # ---------------------------------------------------------------------- fit
    def fit_antecedent(self, X, y=None):
        """Fit (or set) the antecedents only; :meth:`fit` calls it."""
        X = np.atleast_2d(np.asarray(X, float))
        self.n_features_in_ = X.shape[1]
        self.antecedent_features_, self.consequent_features_ = self._features(X.shape[1])
        Z = X[:, self.antecedent_features_]
        names = [self._names()[j] for j in self.antecedent_features_]
        ant = self.antecedent
        if ant is None or (isinstance(ant, str) and ant == "grid"):
            self.antecedent_ = RuleAntecedent.grid(Z, self.n_sets, names=names)
        elif isinstance(ant, str):
            if ant not in _CLUSTER_ENGINES:
                raise ValueError(f"unknown antecedent {ant!r}")
            from fuzzyclust.models import TakagiSugeno

            ts = TakagiSugeno(n_clusters=self.n_rules, antecedent=_CLUSTER_ENGINES[ant],
                              antecedent_features=self.antecedent_features_, consequent="local",
                              random_state=self.random_state, n_init=3)
            ts.fit(X, y)
            self.antecedent_ = GaussianAntecedent(ts.centers_, ts.sigmas_, ts.rule_weights_)
            self.cluster_model_ = ts
        elif isinstance(ant, Antecedent):
            self.antecedent_ = ant
        else:
            raise TypeError("antecedent must be None, a string or an Antecedent")
        self.n_rules_ = self.antecedent_.n_rules
        self.input_min_ = X.min(axis=0)
        self.input_max_ = X.max(axis=0)
        return self

    def fit(self, X, y):
        """Identify the antecedents (unless given) and the consequents."""
        X = np.atleast_2d(np.asarray(X, float))
        y = np.asarray(y, float)
        if y.ndim == 1:
            self._single_output = True
            Y = y[:, None]
        else:
            self._single_output = False
            Y = y
        self.fit_antecedent(X, y)
        self.n_outputs_ = Y.shape[1]
        B = self.antecedent_.firing(X[:, self.antecedent_features_])
        Xe = self._extend(X)
        cons = self.constraints(self) if callable(self.constraints) else self.constraints
        self.theta_, info = estimate_consequents(B, Xe, Y, self.estimation, self.local_weight, cons,
                                                 self.ridge, return_info=True)
        self.qp_info_ = info
        self.interpretation_ = "local" if (self.estimation == "local" or
                                           (self.estimation == "combined" and self.local_weight >= 1)) else "global"
        return self

    def set_consequents(self, theta, interpretation="local"):
        """Set the consequent parameters directly (expert knowledge, tests)."""
        theta = np.asarray(theta, float)
        if theta.ndim == 2:
            theta = theta[:, :, None]
        self.theta_ = theta
        self.n_outputs_ = theta.shape[2]
        self._single_output = self.n_outputs_ == 1
        self.interpretation_ = interpretation
        return self

    @classmethod
    def from_rules(cls, antecedent, theta, order=1, antecedent_features=None, consequent_features=None,
                   n_features=None, interpretation="local", feature_names=None, input_range=None):
        """Build a model from an expert rule base without data."""
        m = cls(antecedent=antecedent, order=order, antecedent_features=antecedent_features,
                consequent_features=consequent_features, feature_names=feature_names)
        n = n_features or antecedent.n_inputs
        m.n_features_in_ = n
        m.antecedent_features_, m.consequent_features_ = m._features(n)
        m.antecedent_ = antecedent
        m.n_rules_ = antecedent.n_rules
        if input_range is None:
            input_range = (np.full(n, -np.inf), np.full(n, np.inf))
        m.input_min_, m.input_max_ = (np.asarray(v, float) for v in input_range)
        return m.set_consequents(theta, interpretation)

    # ----------------------------------------------------------------- predict
    def firing_strengths(self, X, normalize: bool = True):
        r"""(Normalized) degrees of fulfillment :math:`\bar\beta_i(\mathbf{z}_k)`, shape ``(N, c)``."""
        check_is_fitted(self, "theta_")
        X = np.atleast_2d(np.asarray(X, float))
        return self.antecedent_.firing(X[:, self.antecedent_features_], normalize)

    def local_predict(self, X):
        """Outputs of the local models, shape ``(N, c, q)``."""
        X = np.atleast_2d(np.asarray(X, float))
        return np.einsum("np,cpq->ncq", self._extend(X), self.theta_)

    def _predict2d(self, X):
        X = np.atleast_2d(np.asarray(X, float))
        B = self.firing_strengths(X)
        return np.einsum("nc,ncq->nq", B, self.local_predict(X))

    def predict(self, X):
        """Model output :math:`\\hat y=\\sum_i\\bar\\beta_i\\hat y_i`."""
        Y = self._predict2d(X)
        return Y[:, 0] if self._single_output else Y

    # --------------------------------------------------------------- analysis
    @property
    def coef_(self):
        """Local gains :math:`\\mathbf{a}_i`, shape ``(c, q, n)`` (zeros for unused inputs)."""
        c, q = self.n_rules_, self.n_outputs_
        A = np.zeros((c, q, self.n_features_in_))
        if self.order == 1:
            A[:, :, self.consequent_features_] = np.transpose(self.theta_[:, :-1, :], (0, 2, 1))
        return A

    @property
    def intercept_(self):
        """Local offsets :math:`b_i`, shape ``(c, q)``."""
        return self.theta_[:, -1, :]

    def local_models(self):
        """``(coef, intercept)`` of the rules: arrays ``(c, q, n)`` and ``(c, q)``."""
        return self.coef_, self.intercept_

    def jacobian(self, X, method: str = "taylor"):
        r"""Derivative of the model output with respect to the inputs, shape ``(N, q, n)``.

        ``"taylor"``: :math:`\partial\hat y/\partial x_j=\sum_i\bar\beta_ia_{ij}
        +\sum_i\hat y_i\,\partial\bar\beta_i/\partial x_j` (exact derivative,
        book eq. 2.62); ``"lpv"``: only the first term (the gain of the
        interpolated local model, book eq. 2.64).
        """
        X = np.atleast_2d(np.asarray(X, float))
        B = self.firing_strengths(X)
        A = self.coef_
        J = np.einsum("nc,cqj->nqj", B, A)
        if method == "taylor":
            dB = self.antecedent_.firing_gradient(X[:, self.antecedent_features_])
            Yl = self.local_predict(X)
            J[:, :, self.antecedent_features_] += np.einsum("ncz,ncq->nqz", dB, Yl)
        elif method != "lpv":
            raise ValueError("method must be 'taylor' or 'lpv'")
        return J

    def _lpv_offset(self, X):
        B = self.firing_strengths(X)
        return B @ self.intercept_

    def consequent_vector(self, output: int = 0):
        """Rule-major parameter vector of one output (layout of the constraint builders)."""
        return self.theta_[:, :, output].ravel()

    def rule_table(self):
        """Rule base as a :class:`pandas.DataFrame` (antecedent text and consequents)."""
        check_is_fitted(self, "theta_")
        names = self._names()
        ant_names = [names[j] for j in self.antecedent_features_]
        labels = self.antecedent_.rule_labels(ant_names)
        rows = []
        cons_names = [names[j] for j in self.consequent_features_] if self.order == 1 else []
        for i in range(self.n_rules_):
            row = {"rule": i + 1, "if": labels[i]}
            for o in range(self.n_outputs_):
                sfx = "" if self.n_outputs_ == 1 else f"[{o + 1}]"
                for j, nm in enumerate(cons_names):
                    row[f"a_{nm}{sfx}"] = self.theta_[i, j, o]
                row[f"b{sfx}"] = self.theta_[i, -1, o]
            rows.append(row)
        return pd.DataFrame(rows).set_index("rule")

    @property
    def system_(self):
        """The identified model as a :class:`fuzzymbc.fuzzy.FuzzySystem` (first output).

        The antecedent variables are linguistic variables, the rules carry
        constant (``order=0``) or affine consequents over the consequent
        variables; with clustering antecedents every rule has its own
        Gaussian term on every variable.
        """
        return self.to_system()

    def to_system(self, output: int = 0, output_name=None):
        """The rule base of one output as a :class:`fuzzymbc.fuzzy.FuzzySystem`."""
        from .fuzzy.rules import Affine, Constant, Rule
        from .fuzzy.system import FuzzySystem
        from .fuzzy.variables import LinguisticVariable

        check_is_fitted(self, "theta_")
        names = self._names()
        ant_names = [names[j] for j in self.antecedent_features_]
        cons_names = [names[j] for j in self.consequent_features_]
        ant = self.antecedent_
        rng = [(float(self.input_min_[j]), float(self.input_max_[j])) for j in self.antecedent_features_]
        rng = [r if np.all(np.isfinite(r)) else None for r in rng]
        if isinstance(ant, GaussianAntecedent):
            def lab(i, j):
                return f"A{i + 1}" if len(ant_names) == 1 else f"A{i + 1},{j + 1}"

            variables = [LinguisticVariable.gaussian(nm, ant.centers[:, j], ant.sigmas[:, j],
                                                     labels=[lab(i, j) for i in range(ant.n_rules)], universe=rng[j])
                         for j, nm in enumerate(ant_names)]
            terms = [{nm: lab(i, j) for j, nm in enumerate(ant_names)} for i in range(ant.n_rules)]
            weights = ant.weights
        elif isinstance(ant, RuleAntecedent):
            variables = [p.to_variable(nm, universe=rng[j]) if hasattr(p, "to_variable") else p
                         for j, (p, nm) in enumerate(zip(ant.partitions, ant_names, strict=True))]
            terms = [{ant_names[j]: variables[j][int(k)].label for j, k in enumerate(r) if k >= 0}
                     for r in ant.rules]
            weights = np.ones(ant.n_rules)
        else:
            raise TypeError("to_system supports grid and clustering antecedents")
        rules = []
        for i in range(self.n_rules_):
            th = self.theta_[i, :, output]
            if self.order == 0:
                cons = Constant(float(th[-1]))
            else:
                cons = Affine(dict(zip(cons_names, map(float, th[:-1]), strict=True)), float(th[-1]))
            rules.append(Rule(terms[i], cons, float(weights[i])))
        out = output_name or ("y" if self.n_outputs_ == 1 else f"y{output + 1}")
        return FuzzySystem(variables, rules, output=out, consequent_inputs=cons_names,
                           interpretation=self.interpretation_)

    @classmethod
    def from_system(cls, system, input_range=None):
        """A :class:`TSModel` from a Takagi–Sugeno :class:`fuzzymbc.fuzzy.FuzzySystem` (product t-norm).

        The model columns are the antecedent inputs followed by the consequent
        inputs that are not antecedent inputs.
        """
        if system.kind == "mamdani":
            raise TypeError("TSModel needs a Takagi–Sugeno system")
        if system.inference.and_ != "prod":
            raise ValueError("TSModel uses the product t-norm")
        names = list(system.input_names) + [n for n in system.consequent_inputs if n not in system.input_names]
        ant = system.to_antecedent()
        if not np.allclose(system.weights_, 1.0):
            raise ValueError("rule weights are not supported by TSModel; use the FuzzySystem directly")
        order = 0 if system.kind == "ts0" else 1
        cons_idx = [names.index(n) for n in system.consequent_inputs]
        theta = system.theta_ if order == 1 else system.theta_[:, -1:]
        if input_range is None:
            lo = [v.universe[0] for v in system.inputs] + [-np.inf] * (len(names) - system.n_inputs)
            hi = [v.universe[1] for v in system.inputs] + [np.inf] * (len(names) - system.n_inputs)
            input_range = (lo, hi)
        return cls.from_rules(ant, theta, order=order, antecedent_features=list(range(system.n_inputs)),
                              consequent_features=cons_idx, n_features=len(names),
                              interpretation=system.interpretation, feature_names=names, input_range=input_range)

    def describe(self, digits: int = 3) -> str:
        """Human-readable rule base."""
        names = self._names()
        cons_names = [names[j] for j in self.consequent_features_] if self.order == 1 else []
        lines = []
        labels = self.antecedent_.rule_labels([names[j] for j in self.antecedent_features_])
        for i in range(self.n_rules_):
            outs = []
            for o in range(self.n_outputs_):
                terms = [f"{self.theta_[i, j, o]:+.{digits}g} {nm}" for j, nm in enumerate(cons_names)]
                terms.append(f"{self.theta_[i, -1, o]:+.{digits}g}")
                outs.append(" ".join(terms).lstrip("+"))
            lines.append(f"R{i + 1}: if {labels[i]} then y = " + "; ".join(outs))
        return "\n".join(lines)

    def __sklearn_tags__(self):
        tags = super().__sklearn_tags__()
        tags.target_tags.multi_output = True
        return tags


def _as_constraints(c):  # pragma: no cover - convenience
    return c if isinstance(c, LinearConstraints) else LinearConstraints(*c)
