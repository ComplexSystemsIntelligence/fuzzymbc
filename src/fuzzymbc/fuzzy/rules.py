# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""Fuzzy rules and rule bases (book Section 2.3).

A rule has an *antecedent* (the if-part, a condition on the input variables)
and a *consequent* (the then-part):

.. math::
    R_i:\ \text{If } x_1 \text{ is } A_{i,1} \text{ and } \dots \text{ and } x_n
    \text{ is } A_{i,n} \text{ then } y \text{ is } \dots

The antecedent is a mapping ``{variable name: term label}``; a variable that
does not appear in a rule does not constrain it. Three kinds of consequent
make the three classical model types:

=======================  ==================================  ====================
consequent               then-part                           model
=======================  ==================================  ====================
:class:`Term`            :math:`y` is :math:`B_i`            Mamdani (linguistic)
:class:`Constant`        :math:`y=b_i`                       zero-order TS (singleton)
:class:`Affine`          :math:`y=\mathbf a_i^T\mathbf x+b_i` first-order TS
=======================  ==================================  ====================
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np

__all__ = ["Term", "Constant", "Affine", "Rule", "RuleBase"]


@dataclass(frozen=True)
class Term:
    """Linguistic consequent ``y is <label>`` of a Mamdani rule."""

    label: str

    def __str__(self):
        return f"is {self.label}"


@dataclass(frozen=True)
class Constant:
    """Singleton consequent :math:`y=b_i` (zero-order Takagi–Sugeno rule)."""

    value: float

    def __str__(self):
        return f"= {self.value:.4g}"

    def evaluate(self, X, names):
        return np.full(np.atleast_2d(X).shape[0], float(self.value))


@dataclass(frozen=True)
class Affine:
    r"""Affine consequent :math:`y=\sum_j a_{ij}x_j+b_i` (first-order Takagi–Sugeno rule).

    ``coef`` maps variable names to coefficients; variables that are not
    listed have zero coefficient. The consequent variables may differ from
    the antecedent variables (for instance, a dynamic model has only the
    scheduling variables in the antecedents and all regressors in the
    consequents).
    """

    coef: dict = field(default_factory=dict)
    intercept: float = 0.0

    def __str__(self):
        terms = [f"{v:+.4g}·{k}" for k, v in self.coef.items()]
        terms.append(f"{self.intercept:+.4g}")
        return "= " + " ".join(terms).lstrip("+")

    def vector(self, names) -> np.ndarray:
        """Coefficients in the order of ``names`` followed by the intercept."""
        return np.array([self.coef.get(n, 0.0) for n in names] + [self.intercept], float)

    def evaluate(self, X, names):
        X = np.atleast_2d(np.asarray(X, float))
        return X @ self.vector(names)[:-1] + self.intercept


@dataclass
class Rule:
    """One fuzzy rule.

    Parameters
    ----------
    antecedent : dict {variable name: term label}
        The if-part; combined by the t-norm of the inference (``and``).
    consequent : Term, Constant or Affine
    weight : float, default=1.0
        Rule weight (certainty factor) multiplying the degree of fulfillment.

    Examples
    --------
    >>> r = Rule({"e": "negative", "de": "zero"}, Term("increase"))
    >>> print(r)
    if e is negative and de is zero then y is increase
    """

    antecedent: dict
    consequent: object
    weight: float = 1.0

    def __str__(self):
        cond = " and ".join(f"{k} is {v}" for k, v in self.antecedent.items()) or "always"
        w = "" if self.weight == 1.0 else f"  (weight {self.weight:g})"
        return f"if {cond} then y {self.consequent}{w}"


class RuleBase:
    """An ordered collection of rules.

    Examples
    --------
    >>> rb = RuleBase.grid({"x1": ["low", "high"], "x2": ["low", "high"]},
    ...                    lambda labels: Constant(float(labels["x1"] == "high")))
    >>> len(rb), str(rb[3])
    (4, 'if x1 is high and x2 is high then y = 1')
    """

    def __init__(self, rules=()):
        self.rules = list(rules)

    def __len__(self):
        return len(self.rules)

    def __getitem__(self, i):
        return self.rules[i]

    def __iter__(self):
        return iter(self.rules)

    def append(self, rule: Rule):
        self.rules.append(rule)

    def __str__(self):
        return "\n".join(f"R{i + 1}: {r}" for i, r in enumerate(self.rules))

    def __repr__(self):
        return f"RuleBase({len(self)} rules)"

    @classmethod
    def grid(cls, terms: dict, consequent):
        """All combinations of the given terms (a complete rule table).

        ``terms`` maps variable names to term labels; ``consequent`` is a
        function of the dict ``{variable: label}`` of a rule that returns its
        consequent. The first variable changes slowest.
        """
        names = list(terms)
        rules = []
        for combo in itertools.product(*[terms[n] for n in names]):
            labels = dict(zip(names, combo, strict=True))
            rules.append(Rule(labels, consequent(labels)))
        return cls(rules)

    @property
    def kind(self) -> str:
        """``"mamdani"``, ``"ts0"`` or ``"ts1"`` from the consequents (all rules must agree)."""
        kinds = {type(r.consequent) for r in self.rules}
        if kinds == {Term}:
            return "mamdani"
        if kinds <= {Constant, Affine}:
            return "ts1" if Affine in kinds else "ts0"
        raise ValueError("a rule base cannot mix linguistic and functional consequents")

    def table(self):
        """The rule base as a :class:`pandas.DataFrame`."""
        import pandas as pd

        rows = []
        for i, r in enumerate(self.rules):
            row = {"rule": i + 1, **{f"if {k}": v for k, v in r.antecedent.items()}}
            c = r.consequent
            if isinstance(c, Term):
                row["then y"] = c.label
            elif isinstance(c, Constant):
                row["b"] = c.value
            else:
                row.update({f"a_{k}": v for k, v in c.coef.items()})
                row["b"] = c.intercept
            if r.weight != 1.0:
                row["weight"] = r.weight
            rows.append(row)
        return pd.DataFrame(rows).set_index("rule")
