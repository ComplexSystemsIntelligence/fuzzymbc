# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
"""The fuzzy-system core of fuzzymbc: sets, linguistic variables, rules and inference.

Every fuzzy model of the package can be represented by these objects:

* :mod:`~fuzzymbc.fuzzy.sets` – membership functions (triangular, trapezoidal,
  Gaussian, generalized bell, sigmoid, singleton);
* :mod:`~fuzzymbc.fuzzy.variables` – linguistic variables and fuzzy partitions;
* :mod:`~fuzzymbc.fuzzy.rules` – rules with linguistic (Mamdani), constant or
  affine (Takagi–Sugeno) consequents, rule bases;
* :mod:`~fuzzymbc.fuzzy.system` – the inference settings and the fuzzy
  inference system with evaluation, linearization and inversion.

The identification estimators (:class:`~fuzzymbc.TSModel`,
:class:`~fuzzymbc.MMFModel`) return their result in this representation
(``model.system_``).
"""

from .rules import Affine, Constant, Rule, RuleBase, Term
from .sets import (
                   Gaussian,
                   GeneralizedBell,
                   MembershipFunction,
                   Sigmoid,
                   Singleton,
                   Trapezoidal,
                   Triangular,
                   membership_function,
)
from .system import FuzzySystem, Inference
from .variables import LinguisticVariable, default_labels

__all__ = ["MembershipFunction", "Triangular", "Trapezoidal", "Gaussian", "GeneralizedBell", "Sigmoid",
           "Singleton", "membership_function", "LinguisticVariable", "default_labels", "Term", "Constant",
           "Affine", "Rule", "RuleBase", "Inference", "FuzzySystem"]
