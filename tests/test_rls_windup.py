"""Recursive estimation must survive long steady operation."""
import numpy as np
import pytest

from fuzzymbc.identify import recursive_least_squares
from fuzzymbc.identify.consequents import rls_trace_limit

W = np.array([1.0, 2.0, -1.0])


def _data(steady=1000):
    r = np.random.default_rng(0)
    X = np.vstack([r.normal(size=(200, 3)), np.full((steady, 3), 0.5)])
    return X, X @ W + 0.1 * r.normal(size=len(X))


def test_constant_regressors_do_not_spoil_the_estimate():
    X, y = _data()
    th, P = recursive_least_squares(X, y, 0.95, P0=1.0)
    assert np.abs(th - W).max() < 0.1
    assert np.trace(P) <= 30 / 0.95
    np.testing.assert_array_equal(P, P.T)
    # new information is still learned
    Z = np.random.default_rng(1).normal(size=(200, 3))
    th, _ = recursive_least_squares(np.vstack([X, Z]), np.r_[y, Z @ (2 * W)], 0.95, P0=1.0)
    assert np.abs(th - 2 * W).max() < 0.05


def test_safeguard_is_inactive_with_excitation():
    X, y = _data(steady=0)
    a = recursive_least_squares(X, y, 0.98)[0]
    b = recursive_least_squares(X, y, 0.98, max_trace=None)[0]
    np.testing.assert_allclose(a, b, rtol=1e-8)


def test_max_trace_values():
    assert rls_trace_limit(None, np.eye(2)) == np.inf
    assert rls_trace_limit("auto", np.eye(2)) == 20
    assert rls_trace_limit(5, np.eye(2)) == 5
    with pytest.raises(ValueError):
        rls_trace_limit("on", np.eye(2))
