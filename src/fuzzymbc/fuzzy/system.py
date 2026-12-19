# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Fuzzy inference systems: Mamdani and Takagi–Sugeno models (book Sections 2.3–2.6).

A :class:`FuzzySystem` is the complete static fuzzy model: input linguistic
variables, a rule base, an output and the inference settings. The same object
evaluates the three classical model types; the kind follows from the
consequents of the rules (see :mod:`fuzzymbc.fuzzy.rules`).

**Inference, step by step.** For an input vector :math:`\mathbf x`:

1. *fuzzification*: memberships :math:`\mu_{A_{i,j}}(x_j)` of every input in
   every term used by the rules;
2. *degree of fulfillment* of each rule, combining its conditions with a
   t-norm (``and_="prod"``: :math:`w_i=\prod_j\mu_{A_{i,j}}(x_j)`, or
   ``"min"``), multiplied by the rule weight;
3. Takagi–Sugeno: the output is the weighted mean of the rule consequents,
   :math:`\hat y=\sum_i\beta_i(\mathbf x)\,y_i(\mathbf x)` with the normalized
   degrees :math:`\beta_i=w_i/\sum_l w_l`;
4. Mamdani: each consequent set :math:`B_i` is cut (``implication="min"``) or
   scaled (``"prod"``) at :math:`w_i`, the results are aggregated
   (``aggregation="max"`` or ``"sum"``) into one output fuzzy set, which is
   defuzzified (``"centroid"``, ``"bisector"``, ``"mom"``, ``"som"``, ``"lom"``
   or ``"height"`` – the weighted mean of the term peaks).

Takagi–Sugeno systems also offer the operations model-based control needs:
local models, the Jacobian under the global (Taylor) and the local (LPV)
interpretation, linearization at an operating point and inversion.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

from .rules import Affine, Constant, Rule, RuleBase
from .variables import LinguisticVariable

__all__ = ["Inference", "FuzzySystem"]

_TINY = 1e-12


@dataclass
class Inference:
    """Settings of the fuzzy inference.

    Parameters
    ----------
    and_ : {"prod", "min"}
        t-norm combining the conditions of a rule.
    implication : {"min", "prod"}
        Mamdani: how a consequent set is limited by the degree of fulfillment
        (clipping or scaling).
    aggregation : {"max", "sum"}
        Mamdani: how the rule outputs are combined.
    defuzzification : {"centroid", "bisector", "mom", "som", "lom", "height"}
        Mamdani: how a crisp value is obtained from the output fuzzy set.
    resolution : int
        Mamdani: number of points of the output universe.
    """

    and_: str = "prod"
    implication: str = "min"
    aggregation: str = "max"
    defuzzification: str = "centroid"
    resolution: int = 1001

    def __post_init__(self):
        checks = {"and_": ("prod", "min"), "implication": ("min", "prod"), "aggregation": ("max", "sum"),
                  "defuzzification": ("centroid", "bisector", "mom", "som", "lom", "height")}
        for k, allowed in checks.items():
            if getattr(self, k) not in allowed:
                raise ValueError(f"{k} must be one of {allowed}")


class FuzzySystem:
    """A static fuzzy model (fuzzy inference system).

    Parameters
    ----------
    inputs : sequence of LinguisticVariable
        Input variables with their terms; their order defines the columns of
        the input matrix ``X``.
    rules : RuleBase or sequence of Rule
    output : LinguisticVariable or str, default="y"
        The output variable: a linguistic variable for Mamdani systems, a name
        for Takagi–Sugeno systems.
    inference : Inference, optional
    consequent_inputs : sequence of str, optional
        Names of the variables in affine consequents, when they are not the
        input variables of the antecedents (e.g. all regressors of a dynamic
        model). Default: the names of ``inputs``.
    interpretation : {"local", "global"}, default="local"
        Whether the rule consequents may be read one by one as local linear
        models of the modeled system (book Section 2.6); set by the
        identification methods.

    Examples
    --------
    A two-rule first-order Takagi–Sugeno model of :math:`y=x^2`; the rules
    hold the tangents at :math:`x=0.5` and :math:`x=1.5`:

    >>> x = LinguisticVariable.ruspini("x", [0.5, 1.5], labels=["small", "large"])
    >>> fs = FuzzySystem([x], [Rule({"x": "small"}, Affine({"x": 1.0}, -0.25)),
    ...                        Rule({"x": "large"}, Affine({"x": 3.0}, -2.25))])
    >>> fs.kind
    'ts1'
    >>> fs.predict([[0.5], [1.0], [1.5]]).round(3).tolist()
    [0.25, 0.75, 2.25]
    """

    def __init__(self, inputs, rules, output="y", inference=None, consequent_inputs=None,
                 interpretation="local"):
        self.inputs = list(inputs)
        self.rules = rules if isinstance(rules, RuleBase) else RuleBase(rules)
        self.output = output
        self.inference = inference or Inference()
        self.consequent_inputs = list(consequent_inputs) if consequent_inputs is not None else self.input_names
        self.interpretation = interpretation
        self._compile()

    # ---------------------------------------------------------------- set-up
    @property
    def input_names(self) -> list:
        return [v.name for v in self.inputs]

    @property
    def output_name(self) -> str:
        return self.output.name if isinstance(self.output, LinguisticVariable) else str(self.output)

    @property
    def kind(self) -> str:
        """``"mamdani"``, ``"ts0"`` (singleton) or ``"ts1"`` (affine)."""
        return self.rules.kind

    @property
    def n_rules(self) -> int:
        return len(self.rules)

    @property
    def n_inputs(self) -> int:
        return len(self.inputs)

    def _compile(self):
        """Index matrix of the antecedent terms (``-1``: variable absent from the rule)."""
        names = self.input_names
        R = -np.ones((len(self.rules), len(names)), dtype=int)
        for i, r in enumerate(self.rules):
            for var, lab in r.antecedent.items():
                if var not in names:
                    raise KeyError(f"rule {i + 1}: unknown input variable {var!r}")
                R[i, names.index(var)] = self.inputs[names.index(var)].index(lab)
        self.rule_matrix_ = R
        self.weights_ = np.array([r.weight for r in self.rules], float)
        kind = self.kind
        if kind == "mamdani":
            if not isinstance(self.output, LinguisticVariable):
                raise TypeError("a Mamdani system needs a LinguisticVariable output")
            self._out_idx = np.array([self.output.index(r.consequent.label) for r in self.rules])
        else:
            for var in (v for r in self.rules if isinstance(r.consequent, Affine) for v in r.consequent.coef):
                if var not in self.consequent_inputs:
                    raise KeyError(f"consequent variable {var!r} is not among {self.consequent_inputs}")
            self.theta_ = np.array([self._theta_row(r.consequent) for r in self.rules])

    def _theta_row(self, c):
        if isinstance(c, Constant):
            return np.concatenate([np.zeros(len(self.consequent_inputs)), [c.value]])
        return c.vector(self.consequent_inputs)

    def _consequent_X(self, X, Xc=None):
        if Xc is not None:
            return np.atleast_2d(np.asarray(Xc, float))
        if self.consequent_inputs == self.input_names:
            return X
        raise ValueError("pass the consequent inputs Xc: they differ from the antecedent inputs")

    # ------------------------------------------------------------- inference
    def memberships(self, X) -> list:
        """Step 1, fuzzification: one ``(N, n_terms)`` array per input variable."""
        X = np.atleast_2d(np.asarray(X, float))
        return [v.membership(X[:, j]) for j, v in enumerate(self.inputs)]

    def degrees(self, X) -> np.ndarray:
        r"""Step 2, degrees of fulfillment :math:`w_i(\mathbf x)` (rule weights included), ``(N, c)``."""
        X = np.atleast_2d(np.asarray(X, float))
        mus = self.memberships(X)
        W = np.ones((X.shape[0], self.n_rules))
        for j, mu in enumerate(mus):
            idx = self.rule_matrix_[:, j]
            act = idx >= 0
            if self.inference.and_ == "prod":
                W[:, act] *= mu[:, idx[act]]
            else:
                W[:, act] = np.minimum(W[:, act], mu[:, idx[act]])
        return W * self.weights_[None]

    def firing_strengths(self, X, normalize: bool = True) -> np.ndarray:
        r"""Normalized degrees of fulfillment :math:`\beta_i(\mathbf x)=w_i/\sum_l w_l`, ``(N, c)``."""
        W = self.degrees(X)
        if not normalize:
            return W
        s = W.sum(axis=1, keepdims=True)
        return np.divide(W, s, out=np.full_like(W, 1.0 / W.shape[1]), where=s > _TINY)

    def local_outputs(self, X, Xc=None) -> np.ndarray:
        """Outputs of the rule consequents :math:`y_i(\\mathbf x)` (Takagi–Sugeno), ``(N, c)``."""
        self._require_ts()
        X = np.atleast_2d(np.asarray(X, float))
        Xc = self._consequent_X(X, Xc)
        return Xc @ self.theta_[:, :-1].T + self.theta_[:, -1][None]

    def predict(self, X, Xc=None) -> np.ndarray:
        """Crisp model output for every row of ``X``, shape ``(N,)``."""
        X = np.atleast_2d(np.asarray(X, float))
        if self.kind == "mamdani":
            return self._mamdani(X)[0]
        B = self.firing_strengths(X)
        return np.einsum("nc,nc->n", B, self.local_outputs(X, Xc))

    __call__ = predict

    # --- Mamdani -------------------------------------------------------------
    def output_universe(self) -> np.ndarray:
        return np.linspace(*self.output.universe, self.inference.resolution)

    def rule_outputs(self, x) -> tuple:
        """Mamdani, one input vector: the implied set of each rule on the output universe.

        Returns ``(y_grid, M)`` with ``M`` of shape ``(c, resolution)``.
        """
        self._require_mamdani()
        yg = self.output_universe()
        w = self.degrees(np.atleast_2d(x))[0]
        Bm = np.array([self.output[k](yg) for k in self._out_idx])
        M = np.minimum(Bm, w[:, None]) if self.inference.implication == "min" else Bm * w[:, None]
        return yg, M

    def output_set(self, x) -> tuple:
        """Mamdani, one input vector: the aggregated output fuzzy set ``(y_grid, mu)``."""
        yg, M = self.rule_outputs(x)
        mu = M.max(axis=0) if self.inference.aggregation == "max" else np.minimum(M.sum(axis=0), 1.0)
        return yg, mu

    def _mamdani(self, X):
        out = np.empty(X.shape[0])
        for n, x in enumerate(X):
            out[n] = self.defuzzify(*self.output_set(x), x=x)
        return out, None

    def defuzzify(self, yg, mu, x=None) -> float:
        """Crisp value of the output set ``mu`` on ``yg`` by the chosen method."""
        meth = self.inference.defuzzification
        if meth == "height":
            w = self.degrees(np.atleast_2d(x))[0]
            peaks = self.output.peaks[self._out_idx]
            return float(w @ peaks / w.sum()) if w.sum() > _TINY else float(np.mean(self.output.universe))
        if mu.max() <= _TINY:
            return float(np.mean(self.output.universe))
        if meth == "centroid":
            return float(np.trapezoid(mu * yg, yg) / np.trapezoid(mu, yg))
        if meth == "bisector":
            c = np.concatenate([[0.0], np.cumsum(0.5 * (mu[1:] + mu[:-1]) * np.diff(yg))])
            return float(np.interp(0.5 * c[-1], c, yg))
        top = yg[mu >= mu.max() - 1e-9]
        return float({"mom": top.mean(), "som": top.min(), "lom": top.max()}[meth])

    # --- Takagi–Sugeno analysis --------------------------------------------------
    def jacobian(self, X, method: str = "taylor", Xc=None) -> np.ndarray:
        r"""Derivative of the output with respect to the inputs, shape ``(N, n)``.

        ``"taylor"``: exact derivative
        :math:`\partial\hat y/\partial x_j=\sum_i\beta_ia_{ij}+\sum_iy_i\,\partial\beta_i/\partial x_j`
        (global interpretation); ``"lpv"``: the gain of the interpolated local
        models :math:`\sum_i\beta_ia_{ij}` (local interpretation). Requires the
        consequent inputs to equal the antecedent inputs; otherwise use the
        dynamic-model classes, which handle the two sets of variables.
        """
        X = np.atleast_2d(np.asarray(X, float))
        if self.kind == "mamdani":
            return self._numeric_jacobian(X)
        if self.consequent_inputs != self.input_names:
            raise ValueError("jacobian needs equal antecedent and consequent inputs")
        B = self.firing_strengths(X)
        J = B @ self.theta_[:, :-1]
        if method == "taylor":
            J = J + np.einsum("ncj,nc->nj", self._firing_gradient(X), self.local_outputs(X))
        elif method != "lpv":
            raise ValueError("method must be 'taylor' or 'lpv'")
        return J

    def _firing_gradient(self, X):
        h = 1e-6
        G = np.zeros((X.shape[0], self.n_rules, self.n_inputs))
        for j in range(self.n_inputs):
            Xp, Xm = X.copy(), X.copy()
            Xp[:, j] += h
            Xm[:, j] -= h
            G[:, :, j] = (self.firing_strengths(Xp) - self.firing_strengths(Xm)) / (2 * h)
        return G

    def _numeric_jacobian(self, X, h=1e-6):
        J = np.zeros(X.shape)
        for j in range(X.shape[1]):
            Xp, Xm = X.copy(), X.copy()
            Xp[:, j] += h
            Xm[:, j] -= h
            J[:, j] = (self.predict(Xp) - self.predict(Xm)) / (2 * h)
        return J

    def linearize(self, x0, method: str = "taylor") -> tuple:
        r"""Affine approximation :math:`\hat y\approx\mathbf g^T\mathbf x+d` around ``x0``.

        ``"taylor"``: tangent of the model at ``x0``; ``"lpv"``: the local
        models interpolated with the degrees of fulfillment at ``x0``.

        Returns
        -------
        g : (n,) array, d : float
        """
        x0 = np.atleast_2d(np.asarray(x0, float))
        g = self.jacobian(x0, method)[0]
        if method == "lpv" and self.kind != "mamdani":
            d = float(self.firing_strengths(x0)[0] @ self.theta_[:, -1])
        else:
            d = float(self.predict(x0)[0] - g @ x0[0])
        return g, d

    def invert(self, target: float, x, index: int, bounds=None, n_grid: int = 400, prefer=None) -> tuple:
        r"""Input value that makes the output equal to ``target`` (book Section 2.5).

        Solves :math:`\hat y(x_1,\dots,x_{index},\dots)=y^*` for ``x[index]``,
        the other inputs fixed at their values in ``x``. The equation is
        bracketed on a grid of ``bounds`` (default: the universe of the input)
        and refined by Brent's method; of several solutions the one closest to
        ``prefer`` is returned. If the target cannot be reached, the bound with
        the smallest error is returned and ``ok`` is ``False``.

        Returns
        -------
        value : float, ok : bool
        """
        x = np.asarray(x, float).ravel().copy()
        lo, hi = bounds if bounds is not None else self.inputs[index].universe
        grid = np.linspace(lo, hi, n_grid)
        X = np.repeat(x[None], n_grid, axis=0)
        X[:, index] = grid
        r = self.predict(X) - float(target)
        roots = list(grid[r == 0])

        def g(v):
            xx = x.copy()
            xx[index] = v
            return float(self.predict(xx[None])[0] - target)

        for k in np.flatnonzero(np.sign(r[:-1]) * np.sign(r[1:]) < 0):
            roots.append(brentq(g, grid[k], grid[k + 1], xtol=1e-12))
        prefer = x[index] if prefer is None else prefer
        if roots:
            roots = np.asarray(roots)
            return float(roots[np.argmin(np.abs(roots - prefer))]), True
        return float(grid[int(np.argmin(np.abs(r)))]), False

    def local_models(self) -> tuple:
        """Takagi–Sugeno: coefficients ``(c, n_consequent)`` and offsets ``(c,)`` of the rules."""
        self._require_ts()
        return self.theta_[:, :-1].copy(), self.theta_[:, -1].copy()

    # --------------------------------------------------------------- display
    def __str__(self):
        head = {"mamdani": "Mamdani", "ts0": "zero-order Takagi–Sugeno", "ts1": "first-order Takagi–Sugeno"}
        lines = [f"{head[self.kind]} fuzzy system: {self.n_inputs} inputs "
                 f"({', '.join(self.input_names)}), {self.n_rules} rules, output {self.output_name}"]
        lines.append(str(self.rules).replace(" then y ", f" then {self.output_name} "))
        return "\n".join(lines)

    def __repr__(self):
        return f"FuzzySystem(kind={self.kind!r}, inputs={self.input_names}, n_rules={self.n_rules})"

    def rule_table(self):
        """The rule base as a :class:`pandas.DataFrame`."""
        return self.rules.table()

    def _require_ts(self):
        if self.kind == "mamdani":
            raise TypeError("this operation needs a Takagi–Sugeno system")

    def _require_mamdani(self):
        if self.kind != "mamdani":
            raise TypeError("this operation needs a Mamdani system")

    # ------------------------------------------------------------ conversions
    @classmethod
    def takagi_sugeno(cls, inputs, rule_terms, theta, consequent_inputs=None, output="y",
                      interpretation="local", inference=None):
        """Takagi–Sugeno system from a term table and a parameter matrix.

        ``rule_terms`` is a list of dicts ``{variable: label}``, ``theta`` an
        array ``(c, n_consequent + 1)`` of :math:`[\\mathbf a_i^T\\ b_i]` (one
        column: constant consequents).
        """
        inputs = list(inputs)
        cons = list(consequent_inputs) if consequent_inputs is not None else [v.name for v in inputs]
        theta = np.atleast_2d(np.asarray(theta, float))
        rules = []
        for ant, row in zip(rule_terms, theta, strict=True):
            if row.size == 1:
                rules.append(Rule(dict(ant), Constant(float(row[0]))))
            else:
                rules.append(Rule(dict(ant), Affine(dict(zip(cons, map(float, row[:-1]), strict=True)),
                                                    float(row[-1]))))
        return cls(inputs, rules, output=output, consequent_inputs=cons, interpretation=interpretation,
                   inference=inference)

    def to_antecedent(self):
        """The antecedents as a :class:`fuzzymbc.membership.RuleAntecedent` (product t-norm)."""
        from ..membership import RuleAntecedent

        return RuleAntecedent(self.inputs, self.rule_matrix_)
