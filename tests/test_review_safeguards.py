# SPDX-License-Identifier: MIT
"""Regression tests for the safeguards added after the external review (v1.2.1)."""

import numpy as np
import pytest

from fuzzymbc._qp import QPError, solve_qp
from fuzzymbc.identify.consequents import LinearConstraints, project_onto_constraints
from fuzzymbc.identify.constraints import stability_conditions


def test_infeasible_qp_is_not_success():
    res = solve_qp(np.eye(1), [0.0], A=[[1.0], [-1.0]], b=[0.0, -1.0])  # x <= 0 and x >= 1
    assert not res.success
    with pytest.raises(QPError):
        res.checked("test")


def test_unbounded_qp_is_detected():
    res = solve_qp(np.zeros((1, 1)), [-1.0])
    assert not res.success


def test_projection_onto_empty_set_raises():
    con = LinearConstraints(np.array([[1.0], [-1.0]]), np.array([0.0, -1.0]))
    with pytest.raises(QPError):
        project_onto_constraints(np.array([0.5]), np.eye(1), con)


def test_dmc_infeasible_returns_admissible_input():
    from fuzzymbc.control import DMC

    d = DMC(np.ones(5), hp1=1, hp2=1, hc=1, lam=0.0, u_min=0.0, u_max=1.0, du_max=0.1)
    d.reset(u0=[2.0])
    u = d.step(np.zeros((d.preview, 1)), np.zeros(1))
    assert 0.0 <= float(np.ravel(u)[0]) <= 1.0
    assert d.info["status"][-1].startswith("infeasible")


@pytest.mark.parametrize("strategy", ["linearized", "nmpc"])
def test_output_lower_bound_is_respected(strategy):
    from fuzzymbc import ARXModel
    from fuzzymbc.control import LinearMPC

    arx = ARXModel(A=np.zeros((0, 1, 1)), B=np.array([[[1.0]]]), c=np.zeros(1))  # y(k+1) = u(k)
    mpc = LinearMPC(arx, hp1=1, hp2=1, hc=1, lam=0.0, y_min=1.0, strategy=strategy)
    mpc.reset(np.zeros(1), np.zeros(1))
    u = mpc.step(np.zeros((mpc.preview, 1)), np.zeros(1))
    assert float(np.ravel(u)[0]) == pytest.approx(1.0, abs=1e-6)


def test_legacy_stability_conditions_are_not_sufficient():
    a = np.array([2.0, -2.98, 1.98, -0.494])
    G, h = stability_conditions(4, "book")
    assert np.all(G @ a <= h)
    assert np.max(np.abs(np.roots(np.r_[1.0, -a]))) > 1.29


def test_exact_conditions_exclude_unit_root():
    G, h = stability_conditions(2, "exact")
    assert np.any(G @ np.array([1.0, 0.0]) > h)


def test_pdc_certificate_rejects_bad_gains():
    from fuzzymbc.analysis import pdc_certificate

    A = [np.array([[1.2]])]
    B = [np.array([[1.0]])]
    cert = pdc_certificate(A, B, np.array([[[0.0]]]), np.eye(1), decay=1.0)
    assert not cert["ok"]
    cert = pdc_certificate(A, B, np.array([[[0.7]]]), np.eye(1), decay=0.9)
    assert cert["ok"]
