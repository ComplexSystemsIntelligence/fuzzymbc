"""Closed-loop tests of the controllers."""

import numpy as np

from fuzzymbc import FuzzyNARX, Partition, RuleAntecedent, TSModel
from fuzzymbc.control import (
    DMC,
    FuzzyMPC,
    InverseModelController,
    LinearMPC,
    PIController,
    dynamic_matrix,
    simulate_closed_loop,
)
from fuzzymbc.processes import HammersteinSystem, LiquidLevelTank


def hammerstein_models():
    rng = np.random.default_rng(0)
    u = rng.uniform(1.0, 2.0, 800)
    y = HammersteinSystem().simulate(u)[:, 0]
    ant = RuleAntecedent([Partition.ruspini([1.0, 2.0])])
    return {est: FuzzyNARX(TSModel(antecedent=ant, antecedent_features=[1], estimation=est), na=1, nb=1).fit(u, y)
            for est in ("local", "global")}


def test_dynamic_matrix_structure():
    S = np.arange(1, 6, dtype=float)
    Th = dynamic_matrix(S, 1, 5, 2)
    assert Th.shape == (5, 2)
    assert np.allclose(Th[:, 0], S) and np.allclose(Th[1:, 1], S[:-1]) and Th[0, 1] == 0


def test_global_model_needs_taylor_linearization():
    models = hammerstein_models()
    r = np.repeat([4.5, 6.0, 7.0, 5.0], 40)
    mse = {}
    for est in ("local", "global"):
        for lin in ("lpv", "taylor"):
            c = FuzzyMPC(models[est], hp2=5, hc=1, lam=0.0, linearization=lin, u_min=1, u_max=2)
            mse[(est, lin)] = float(simulate_closed_loop(HammersteinSystem(), c, r).mse[0])
    assert mse[("global", "lpv")] > 1.2 * mse[("global", "taylor")]
    assert mse[("local", "lpv")] < 1.1 * mse[("global", "taylor")]


def test_nmpc_tracks_and_respects_bounds():
    m = hammerstein_models()["global"]
    r = np.repeat([4.5, 6.0, 7.5], 40)
    c = FuzzyMPC(m, hp2=5, hc=2, lam=0.0, strategy="nmpc", u_min=1.0, u_max=2.0)
    res = simulate_closed_loop(HammersteinSystem(), c, r)
    assert np.all(res.u >= 1.0 - 1e-9) and np.all(res.u <= 2.0 + 1e-9)
    assert abs(res.y[-1, 0] - 7.5) < 0.05


def test_imc_removes_offset_on_level_tank():
    rng = np.random.default_rng(0)
    u = np.repeat(rng.uniform(0, 15, 300), 5)
    y = LiquidLevelTank().simulate(u, x0=[50.0])[:, 0]
    m = FuzzyNARX(TSModel(n_sets=[5, 5]), na=1, nb=1).fit(u, y)
    r = np.r_[np.full(60, 20.0), np.full(60, 60.0)]
    res = simulate_closed_loop(LiquidLevelTank(), InverseModelController(m, 0.3, 0.5, u_min=0, u_max=15), r, x0=[20.0])
    assert abs(res.y[-1, 0] - 60.0) < 0.2


def test_linear_mpc_and_dmc_and_pi_run():
    from fuzzymbc import ARXModel

    arx = ARXModel(A=[0.9], B=[0.1], c=0.0, nk=1)
    r = np.repeat([1.0, 2.0], 30)

    class Plant(HammersteinSystem):
        @staticmethod
        def static(u):
            return np.asarray(u, float)

    for ctrl in (LinearMPC(arx, hp2=8, hc=2, lam=0.01), DMC(arx.step_response(40)[:, 0, 0], hp2=8, hc=2, lam=0.01),
                 PIController(2.0, 5.0, 1.0)):
        p = Plant()
        p.u_min = p.u_max = None
        res = simulate_closed_loop(p, ctrl, r, x0=[1.0], u0=[1.0])
        assert abs(res.y[-1, 0] - 2.0) < 0.05


def test_fuzzy_pi_controller_tracks_like_pi():
    from fuzzymbc.control import FuzzyPIController
    from fuzzymbc.fuzzy import FuzzySystem, Inference, LinguisticVariable, RuleBase, Term, Triangular

    labels = ["negative", "zero", "positive"]
    e = LinguisticVariable.ruspini("e", [-1, 0, 1], labels=labels)
    de = LinguisticVariable.ruspini("de", [-1, 0, 1], labels=labels)
    peaks = {"NB": -1, "NS": -0.5, "ZE": 0, "PS": 0.5, "PB": 1}
    du = LinguisticVariable("du", [Triangular(p - 0.5, p, p + 0.5, label=t) for t, p in peaks.items()])
    out = {-2: "NB", -1: "NS", 0: "ZE", 1: "PS", 2: "PB"}
    lev = {"negative": -1, "zero": 0, "positive": 1}
    rules = RuleBase.grid({"e": labels, "de": labels}, lambda t: Term(out[lev[t["e"]] + lev[t["de"]]]))
    fis = FuzzySystem([e, de], rules, output=du, inference=Inference())
    # near the origin the rule base is nearly linear: f(x1, x2) ~ (x1 + x2) / 2
    assert abs(fis.predict([[0.5, 0.5]])[0] - 0.5) < 0.01

    class Plant(HammersteinSystem):
        @staticmethod
        def static(u):
            return np.asarray(u, float)

    p = Plant()
    p.u_min = p.u_max = None
    ctrl = FuzzyPIController(fis, Ke=0.5, Kde=1.0, Kdu=1.0)
    res = simulate_closed_loop(p, ctrl, np.full(200, 2.0), x0=[1.0], u0=[1.0])
    assert abs(res.y[-1, 0] - 2.0) < 0.02
