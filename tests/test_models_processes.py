"""Block-oriented models, processes and regression tests against the data and MATLAB results of the 2003 book."""

import pathlib

import numpy as np

from fuzzymbc import HFCM, FirstOrderIRM, FuzzyHammerstein, FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.datasets import (load_distillation_identification, load_ph_titration, load_water_heater_steady_states)
from fuzzymbc.processes import DistillationColumn, HammersteinSystem, PHProcess, WaterHeater

DATA = pathlib.Path(__file__).parent / "data"


def test_fuzzy_hammerstein_methods_recover_system():
    rng = np.random.default_rng(0)
    u = rng.uniform(0.8, 2.2, 800)
    v = 3 * u**2 - 5 * u + 6
    y = np.full(800, 4.0)
    for k in range(2, 800):
        y[k] = 1.2 * y[k - 1] - 0.35 * y[k - 2] + 0.1 * v[k - 1] + 0.05 * v[k - 2]
    g = np.linspace(0.85, 2.15, 9)
    for method in ("alternating", "projection"):
        fh = FuzzyHammerstein(np.linspace(0.8, 2.2, 8), na=2, nb=2, monotone=None, method=method).fit(u, y)
        assert np.allclose(fh.a_, [1.2, -0.35], atol=2e-3)
        assert np.max(np.abs(fh.static(g) - (3 * g**2 - 5 * g + 6))) < 0.05


def test_hfcm_unit_gain_and_static_map():
    us = np.linspace(0, 1, 11)
    static = TSModel(antecedent=RuleAntecedent([Partition.ruspini(us)]), order=0).fit(us[:, None], us**2)
    m = HFCM(static, FirstOrderIRM(tau=4.0), n_irm=80, dt=1.0)
    assert np.isclose(m.weights().sum(), 1.0)
    assert np.isclose(m.simulate(np.full(200, 0.5), u0=0.0)[-1], 0.25, atol=1e-6)


def test_ph_process_matches_book_titration_curve():
    tit = load_ph_titration()
    assert np.max(np.abs(PHProcess().titration_curve(tit.f_naoh) - tit.ph)) < 1e-10


def test_water_heater_matches_book_steady_states():
    st = load_water_heater_steady_states()
    wh = WaterHeater()
    for i, F in enumerate(st.F):
        for j, u in enumerate(st.u):
            assert abs(wh.steady_state([u], [F, 11.8, 21.6])[0] - st.T_out[i, j]) < 1e-9


def test_distillation_nominal_point_and_replay():
    col = DistillationColumn()
    assert np.allclose(col.measure(), [0.01, 0.01], atol=1e-6)
    d = load_distillation_identification()
    ys = col.simulate(d.u[:150])
    assert np.max(np.sqrt(np.mean((ys - d.y[:150]) ** 2, axis=0))) < 2e-4


def test_mimo_local_estimates_reproduce_matlab_model():
    ref = np.load(DATA / "matlab_fmodel.npz")
    d = load_distillation_identification()
    cores = [0.0025, 0.005, 0.01, 0.0125]
    ant = RuleAntecedent([Partition.ruspini(cores), Partition.ruspini(cores)])
    m = FuzzyNARX(TSModel(antecedent=ant, antecedent_features=[0, 1], estimation="local", ridge=0.0),
                  na=2, nb=2).fit(d.u, d.y)
    th = m.model_.theta_
    for i in range(4):
        for j in range(4):
            r = i * 4 + j
            for lag in range(2):
                assert np.allclose(th[r, 2 * lag:2 * lag + 2, :].T, ref["fA"][i, j, lag], atol=2e-4, rtol=1e-3)
                assert np.allclose(th[r, 4 + 2 * lag:6 + 2 * lag, :].T, ref["fB"][i, j, lag], atol=2e-5, rtol=1e-3)
            assert np.allclose(th[r, -1], ref["fC"][i, j], atol=2e-5)


def test_hammerstein_system_static_map():
    p = HammersteinSystem()
    assert np.isclose(p.steady_state([1.5])[0], 3 * 1.5**2 - 5 * 1.5 + 6)
