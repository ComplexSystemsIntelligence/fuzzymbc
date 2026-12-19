"""Tests of the fuzzy-system core (sets, variables, rules, inference)."""

import numpy as np
import pytest

from fuzzymbc import TSModel
from fuzzymbc.fuzzy import (
    Affine,
    Constant,
    FuzzySystem,
    Gaussian,
    GeneralizedBell,
    Inference,
    LinguisticVariable,
    Rule,
    RuleBase,
    Sigmoid,
    Singleton,
    Term,
    Trapezoidal,
    Triangular,
    membership_function,
)


def test_membership_functions_shapes_and_derivatives():
    x = np.linspace(-3, 3, 601) + 0.00371   # no grid point on a kink
    for mf in [Triangular(-1, 0, 2), Trapezoidal(-2, -1, 0, 2), Gaussian(0.3, 0.8), GeneralizedBell(1, 2, 0),
               Sigmoid(2, 0.5)]:
        mu = mf(x)
        assert mu.min() >= 0 and mu.max() <= 1
        num = (mf(x + 1e-6) - mf(x - 1e-6)) / 2e-6
        assert np.allclose(mf.derivative(x), num, atol=1e-4)
    assert Triangular(0, 1, 2).core == (1, 1) and Trapezoidal(0, 1, 2, 3).support == (0, 3)
    assert Singleton(2.0)(np.array([2.0, 2.1])).tolist() == [1.0, 0.0]
    assert membership_function("triangle", 0, 1, 2) == Triangular(0, 1, 2)
    with pytest.raises(ValueError):
        Triangular(2, 1, 0)
    assert Trapezoidal(0, 1, 2, 3).alpha_cut(0.5) == pytest.approx((0.5, 2.5), abs=1e-3)


def test_ruspini_partition_of_unity():
    v = LinguisticVariable.ruspini("x", [0, 1, 3, 4])
    assert v.is_ruspini()
    assert v.fuzzify(2.0) == pytest.approx({"very small": 0, "small": 0.5, "large": 0.5, "very large": 0})
    assert np.allclose(v.membership([-10, 10]).sum(axis=1), 1)    # open shoulders


def _mamdani_controller(**inf):
    e = LinguisticVariable.ruspini("e", [-1, 0, 1], labels=["negative", "zero", "positive"])
    de = LinguisticVariable.ruspini("de", [-1, 0, 1], labels=["negative", "zero", "positive"])
    du = LinguisticVariable("du", [Triangular(-2, -1, 0, label="decrease"), Triangular(-1, 0, 1, label="hold"),
                                   Triangular(0, 1, 2, label="increase")], universe=(-2, 2))
    table = {("negative", "negative"): "decrease", ("negative", "zero"): "decrease", ("negative", "positive"): "hold",
             ("zero", "negative"): "decrease", ("zero", "zero"): "hold", ("zero", "positive"): "increase",
             ("positive", "negative"): "hold", ("positive", "zero"): "increase",
             ("positive", "positive"): "increase"}
    rb = RuleBase.grid({"e": e.labels, "de": de.labels}, lambda t: Term(table[(t["e"], t["de"])]))
    return FuzzySystem([e, de], rb, output=du, inference=Inference(**inf))


def test_mamdani_controller_is_odd_and_monotone():
    fs = _mamdani_controller()
    assert fs.kind == "mamdani" and fs.n_rules == 9
    assert fs.predict([[0.0, 0.0]])[0] == pytest.approx(0.0, abs=1e-9)
    x = np.linspace(-1, 1, 21)
    y = fs.predict(np.column_stack([x, np.zeros_like(x)]))
    assert np.all(np.diff(y) >= -1e-9) and np.allclose(y, -y[::-1], atol=1e-9)
    for d in ["centroid", "bisector", "mom", "height"]:
        assert abs(_mamdani_controller(defuzzification=d).predict([[0.5, 0.2]])[0]) <= 1.0
    yg, mu = fs.output_set([0.5, 0.0])
    assert mu.max() == pytest.approx(0.5)


def test_singleton_mamdani_with_height_equals_zero_order_ts():
    x = LinguisticVariable.ruspini("x", [0, 1, 2])
    out = LinguisticVariable("y", [Triangular(-0.5, 0, 0.5, label="zero"), Triangular(0.5, 1, 1.5, label="one"),
                                   Triangular(3.5, 4, 4.5, label="four")], universe=(-1, 5))
    mam = FuzzySystem([x], [Rule({"x": "small"}, Term("zero")), Rule({"x": "medium"}, Term("one")),
                            Rule({"x": "large"}, Term("four"))], output=out,
                      inference=Inference(defuzzification="height"))
    ts = FuzzySystem([x], [Rule({"x": "small"}, Constant(0)), Rule({"x": "medium"}, Constant(1)),
                           Rule({"x": "large"}, Constant(4))])
    X = np.linspace(0, 2, 41)[:, None]
    assert np.allclose(mam.predict(X), ts.predict(X))
    assert np.allclose(ts.predict(X)[::20], [0, 1, 4])      # interpolation of the singletons


def test_ts_jacobian_linearize_invert():
    x = LinguisticVariable.ruspini("x", [0.5, 1.5], labels=["small", "large"])
    fs = FuzzySystem([x], [Rule({"x": "small"}, Affine({"x": 1.0}, -0.25)),
                           Rule({"x": "large"}, Affine({"x": 3.0}, -2.25))])
    X = np.linspace(0.6, 1.4, 9)[:, None]
    num = (fs.predict(X + 1e-6) - fs.predict(X - 1e-6)) / 2e-6
    assert np.allclose(fs.jacobian(X, "taylor")[:, 0], num, atol=1e-5)
    g, d = fs.linearize([1.0], "lpv")
    assert g[0] == pytest.approx(2.0) and d == pytest.approx(-1.25)
    v, ok = fs.invert(1.0, [0.0], 0, bounds=(0.5, 1.5))
    assert ok and fs.predict([[v]])[0] == pytest.approx(1.0)


def test_tsmodel_round_trip():
    rng = np.random.default_rng(0)
    X = rng.uniform(-1, 1, (300, 2))
    y = np.sin(2 * X[:, 0]) + X[:, 1] ** 2
    for ant in [None, "gk"]:
        m = TSModel(antecedent=ant, n_sets=4, n_rules=5, random_state=0).fit(X, y)
        fs = m.system_
        assert np.allclose(fs.predict(X), m.predict(X), atol=1e-10)
    m = TSModel(n_sets=[3, 2]).fit(X, y)
    m2 = TSModel.from_system(m.system_)
    assert np.allclose(m2.predict(X), m.predict(X), atol=1e-10)
    assert "if x1 is" in str(m.system_)
    assert len(m.system_.rule_table()) == 6
