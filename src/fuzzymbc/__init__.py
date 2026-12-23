# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
"""fuzzymbc — fuzzy model identification and fuzzy model-based control.

The Python companion of the open book *Fuzzy Model Identification for
Control* (2nd edition), successor of the MATLAB programs of J. Abonyi,
*Fuzzy Model Identification for Control*, Birkhäuser, Boston, 2003.

Subpackages
-----------
fuzzy      the fuzzy-system core: membership functions, linguistic variables, rules,
           Mamdani and Takagi–Sugeno inference (``FuzzySystem``)
identify   consequent estimation, prior-knowledge constraints, structure selection,
           evolving (eTS) and gradient-trained (MBGD-RDA) TS models
dynamic    fuzzy NARX, hybrid fuzzy convolution (HFCM) and fuzzy Hammerstein models,
           local ARX models and their state-space realization
analysis   steady states, local stability, Lyapunov and PDC LMIs
control    inverse/IMC, predictor-corrector, GPC/MPC, nonlinear MPC, FH-MPC, adaptive MPC
processes  first-principles simulators of the case studies
datasets   data of the 2003 book and external benchmarks
"""

from .dynamic import (
                    HFCM,
                    ARXModel,
                    DynamicModel,
                    FirstOrderIRM,
                    FuzzyHammerstein,
                    FuzzyNARX,
                    GammaIRM,
                    TabulatedIRM,
                    make_regressors,
)
from .fuzzy import (
                    Affine,
                    Constant,
                    FuzzySystem,
                    Gaussian,
                    Inference,
                    LinguisticVariable,
                    Rule,
                    RuleBase,
                    Term,
                    Trapezoidal,
                    Triangular,
)
from .identify import (
                    EvolvingTS,
                    GradientTSK,
                    LinearConstraints,
                    arx_constraints,
                    estimate_consequents,
                    grid_monotonicity,
)
from .membership import FuzzySet, GaussianAntecedent, Partition, RuleAntecedent
from .mmf import MMFModel
from .ts import TSModel

__version__ = "1.2.2"

__all__ = [
    "FuzzySystem", "LinguisticVariable", "Rule", "RuleBase", "Term", "Constant", "Affine", "Inference",
    "Triangular", "Trapezoidal", "Gaussian", "DynamicModel",
    "TSModel", "MMFModel", "FuzzyNARX", "HFCM", "FuzzyHammerstein", "ARXModel", "FirstOrderIRM", "GammaIRM",
    "TabulatedIRM", "make_regressors", "Partition", "FuzzySet", "RuleAntecedent", "GaussianAntecedent",
    "LinearConstraints", "arx_constraints", "grid_monotonicity", "estimate_consequents", "EvolvingTS",
    "GradientTSK", "__version__",
]
