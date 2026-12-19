"""Unit tests of the membership functions, TS models, constraints and local models."""

import numpy as np
import pytest

from fuzzymbc import (
    ARXModel,
    FuzzyNARX,
    GaussianAntecedent,
    LinearConstraints,
    MMFModel,
    Partition,
    RuleAntecedent,
    TSModel,
    arx_constraints,
    estimate_consequents,
    grid_monotonicity,
)
from fuzzymbc.identify import project_onto_constraints, recursive_least_squares, stability_conditions


def fd_grad(f, X, h=1e-6):
    G = []
    for j in range(X.shape[1]):
        e = np.zeros(X.shape[1])
        e[j] = h
        G.append((f(X + e) - f(X - e)) / (2 * h))
    return np.stack(G, axis=-1)


def test_ruspini_partition_of_unity():
    p = Partition.ruspini([0.0, 0.3, 1.0, 2.5])
    x = np.linspace(-1, 4, 500)
    assert np.allclose(p.membership(x).sum(1), 1.0)


@pytest.mark.parametrize("ant", [
    RuleAntecedent([Partition.uniform(0, 1, 3), Partition.uniform(0, 1, 4)]),
    GaussianAntecedent([[0.2, 0.3], [0.7, 0.6], [0.5, 0.9]], [[0.2, 0.3], [0.25, 0.2], [0.3, 0.3]], [1.0, 0.5, 2.0]),
])
def test_firing_gradient_matches_finite_differences(ant):
    Z = np.random.default_rng(0).uniform(0.05, 0.95, (40, 2))
    Z = Z[np.min(np.abs(Z[:, :, None] - np.array([0, 1 / 3, 0.5, 2 / 3, 1])[None, None]), axis=(1, 2)) > 1e-3]
    G = ant.firing_gradient(Z)
    N = fd_grad(lambda X: ant.firing(X), Z)
    assert np.max(np.abs(G - N)) < 1e-6


def test_global_ts_is_exact_on_quadratic():
    rng = np.random.default_rng(0)
    X = rng.random((100, 2))
    y = X[:, 0] ** 2 + X[:, 1]
    m = TSModel(n_sets=[3, 3], estimation="global").fit(X, y)
    assert np.mean((m.predict(X) - y) ** 2) < 1e-14
    assert m.interpretation_ == "global"


def test_taylor_jacobian_and_inversion():
    rng = np.random.default_rng(1)
    X = rng.uniform(-1, 1, (300, 2))
    y = np.sin(2 * X[:, 0]) + X[:, 1] ** 3
    m = TSModel(n_sets=[5, 4]).fit(X, y)
    x0 = np.array([[0.13, -0.27]])
    J = m.jacobian(x0, "taylor")[0, 0]
    assert np.allclose(J, fd_grad(m.predict, x0)[0], atol=1e-6)
    target = float(m.predict(x0)[0]) + 0.1
    v, ok = m.invert(target, x0[0], 0)
    xx = x0[0].copy()
    xx[0] = v
    assert ok and abs(m.predict(xx[None])[0] - target) < 1e-9


def test_lpv_linearization_of_local_models():
    X = np.linspace(-1, 1, 201)[:, None]
    m = TSModel(n_sets=9).fit(X, X[:, 0] ** 2)
    J, d = m.linearize([0.5], "lpv")
    assert abs(J[0, 0] - 1.0) < 0.05


def test_stability_conditions():
    rng = np.random.default_rng(0)
    a = rng.uniform(-2.5, 2.5, (4000, 2))
    stable = np.array([np.all(np.abs(np.roots([1, -a1, -a2])) < 1) for a1, a2 in a])
    G, h = stability_conditions(2, "exact")
    assert np.all(np.all(a @ G.T <= h, axis=1) == stable)
    for na in (1, 2):
        G, h = stability_conditions(na, "book")
        aa = rng.uniform(-2.5, 2.5, (4000, na))
        inside = np.all(aa @ G.T <= h + 1e-12, axis=1)
        assert all(np.all(np.abs(np.roots(np.r_[1, -v])) <= 1 + 1e-9) for v in aa[inside])


def test_constrained_estimation_satisfies_constraints():
    rng = np.random.default_rng(2)
    N, c = 300, 3
    B = rng.dirichlet(np.ones(c), N)
    Xe = np.column_stack([rng.normal(size=(N, 3)), np.ones(N)])      # [y(k), y(k-1), u(k), 1]
    y = Xe @ np.array([1.4, -0.3, 0.5, 0.1]) + 0.1 * rng.normal(size=N)
    C = arx_constraints(c, 2, 1, stable="exact", gain=(0.0, 1.0))
    th = estimate_consequents(B, Xe, y, "global", constraints=C)[:, :, 0].ravel()
    assert C.violation(th) < 1e-7
    free = estimate_consequents(B, Xe, y, "global")[:, :, 0].ravel()
    assert C.violation(free) > 1e-3


def test_rls_and_projection():
    rng = np.random.default_rng(3)
    X = rng.normal(size=(500, 3))
    th_true = np.array([1.0, -2.0, 0.5])
    th, P = recursive_least_squares(X, X @ th_true, P0=1e8)
    assert np.allclose(th, th_true, atol=1e-5)
    C = LinearConstraints(np.zeros((0, 3)), np.zeros(0), np.array([[1.0, 1.0, 0.0]]), np.array([0.0]))
    p = project_onto_constraints(th, P, C)
    assert abs(p[0] + p[1]) < 1e-9


def test_grid_monotonicity():
    C = grid_monotonicity([3, 2], min_step=0.5)
    assert C.violation(np.array([0, 1, 1, 2, 2, 3.0])) == 0.0
    assert C.violation(np.array([0, 1, 1, 2, 0.8, 3.0])) > 0


def test_arx_state_space_realization():
    arx = ARXModel(A=[1.2, -0.4], B=[0.3, 0.1], c=0.05, nk=2)
    u = np.random.default_rng(0).normal(size=60)
    up = np.r_[np.zeros(3), u]                     # zero input history
    yp = np.zeros(63)                              # zero output history, y(0) = 0 given
    for k in range(4, 63):
        yp[k] = 1.2 * yp[k - 1] - 0.4 * yp[k - 2] + 0.3 * up[k - 2] + 0.1 * up[k - 3] + 0.05
    ys = arx.simulate(u)[:, 0]
    assert np.allclose(ys, yp[3:], atol=1e-12)
    assert np.allclose(arx.dcgain, 0.4 / 0.2)
    assert np.isclose(arx.step_response(200)[-1, 0, 0], 2.0, atol=1e-6)


def test_narx_forecast_and_steady_state():
    rng = np.random.default_rng(0)
    u = rng.uniform(0, 1, 500)
    y = np.zeros(500)
    for k in range(2, 500):
        y[k] = 1.2 * y[k - 1] - 0.4 * y[k - 2] + 0.3 * u[k - 2] ** 2
    m = FuzzyNARX(TSModel(n_sets=5), na=2, nb=1, nk=2, scheduling=["u(k-2)"]).fit(u, y)
    sim = m.simulate(u, y[:3])
    k = 250
    f = m.forecast(sim[k - 3:k + 1], u[k - 4:k], u[k:k + 15])
    assert np.allclose(f[:, 0], sim[k + 1:k + 16])
    assert abs(m.steady_state(0.5) - 0.3 * 0.25 / 0.2) < 0.02


def test_mmf_partition_and_exactness():
    rng = np.random.default_rng(0)
    X = rng.uniform(0, 1, (200, 2))
    y = 2 * X[:, 0] - X[:, 1] + 0.3
    m = MMFModel(n_nodes=12).fit(X, y)
    assert np.allclose(m.memberships(X).sum(1), 1.0)
    assert np.max(np.abs(m.predict(X) - y)) < 1e-9                  # affine functions are exact
    lp = m.local_parameters()
    assert np.allclose(lp[:, :2], [2.0, -1.0], atol=1e-8)
    verts, M = m.simplex_maps()[0]
    assert np.allclose(M @ m.values_[verts], lp[0])
