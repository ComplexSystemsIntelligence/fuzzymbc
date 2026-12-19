# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
r"""First-principles simulators of the case studies (book Appendix A).

* :class:`PHProcess` — weak acid/strong base neutralization in a CSTR (A.1);
* :class:`WaterHeater` — electrical water heater, distributed parameters (A.2);
* :class:`DistillationColumn` — Skogestad's column A, LV configuration (A.3);
* :class:`LiquidLevelTank` — single tank with square-root outflow (A.4);
* :class:`HammersteinSystem` — the first-order Hammerstein test system of
  Examples 3.2, 4.2 and 5.3;
* :class:`TwoTankSystem` — two interacting tanks (a nonlinear MIMO benchmark).
"""

from __future__ import annotations

import numpy as np

from .base import DiscreteProcess, Process

__all__ = ["PHProcess", "WaterHeater", "DistillationColumn", "LiquidLevelTank", "HammersteinSystem",
           "TwoTankSystem", "ph_from_state"]


# --------------------------------------------------------------------- pH
def ph_from_state(na, ac, Ka=1.753e-5, Kw=1e-14):
    r"""pH from the sodium and total acetate concentrations (book eq. A.6).

    Solves :math:`[H^+]^3+[H^+]^2(K_a+[Na^+])+[H^+]([Na^+]K_a-[HAC+AC^-]K_a-K_w)-K_wK_a=0`.
    """
    na = np.atleast_1d(np.asarray(na, float))
    ac = np.atleast_1d(np.asarray(ac, float))
    out = np.empty(np.broadcast(na, ac).shape)
    for i, (n, a) in enumerate(np.broadcast(na, ac)):
        r = np.roots([1.0, Ka + n, n * Ka - a * Ka - Kw, -Kw * Ka])
        r = r[(np.abs(r.imag) < 1e-12 * max(1, np.abs(r).max())) & (r.real > 0)].real
        out.flat[i] = -np.log10(r.max())
    return out if out.size > 1 else float(out[0])


class PHProcess(Process):
    r"""pH neutralization of acetic acid by NaOH in a CSTR (Appendix A.1).

    States :math:`[\mathrm{Na}^+]`, :math:`[\mathrm{HAC}+\mathrm{AC}^-]`
    (mol/l); input :math:`F_{NaOH}` (l/min); disturbance :math:`F_{HAC}`
    (l/min); output pH. Time unit: minute, sampling time 0.2 min.

    .. math::
        V\frac{d[HAC+AC^-]}{dt}=F_{HAC}[HAC]_{in}-(F_{HAC}+F_{NaOH})[HAC+AC^-],\quad
        V\frac{d[Na^+]}{dt}=F_{NaOH}[NaOH]_{in}-(F_{HAC}+F_{NaOH})[Na^+].
    """

    dt = 0.2
    time_unit = "min"
    input_names = ["F_NaOH"]
    output_names = ["pH"]
    disturbance_names = ["F_HAC"]

    def __init__(self, x0=None, V=1000.0, naoh_in=0.05, hac_in=0.32, Ka=1.753e-5, Kw=1e-14,
                 u_min=500.0, u_max=530.0):
        self.V, self.naoh_in, self.hac_in, self.Ka, self.Kw = V, naoh_in, hac_in, Ka, Kw
        self.u0 = np.array([515.0])
        self.d0 = np.array([81.0])
        self.u_min, self.u_max = np.array([u_min]), np.array([u_max])
        super().__init__(x0)

    def initial_state(self):
        return np.array([0.0432, 0.0432])

    def rhs(self, t, x, u, d):
        F, Fa = float(u[0]), float(d[0])
        na, ac = x
        return np.array([(F * self.naoh_in - (Fa + F) * na) / self.V,
                         (Fa * self.hac_in - (Fa + F) * ac) / self.V])

    def output(self, x, d=None):
        return np.array([ph_from_state(x[0], x[1], self.Ka, self.Kw)])

    def steady_state_state(self, u=None, d=None, x_guess=None):
        F = float((self.u0 if u is None else np.atleast_1d(u))[0])
        Fa = float((self.d0 if d is None else np.atleast_1d(d))[0])
        return np.array([F * self.naoh_in / (F + Fa), Fa * self.hac_in / (F + Fa)])

    def titration_curve(self, F):
        """Steady-state pH as a function of :math:`F_{NaOH}` (analytic)."""
        return np.array([self.steady_state([f])[0] for f in np.atleast_1d(F)])


# ----------------------------------------------------------- water heater
class WaterHeater(Process):
    r"""Electrical water heater with distributed parameters (Appendix A.2).

    Three heat balances (cartridge :math:`h`, water :math:`w`, pipe wall
    :math:`p`) are discretized into ``n_cells`` compartments of equal volume:

    .. math::
        V_h\rho_hC_{ph}\dot T_h&=Q(u)-\alpha_1A_1(T_h-T_w),\\
        V_w\rho_wC_{pw}\dot T_w+(F\rho C_p)_w\,\partial_zT_w&=\alpha_1A_1(T_h-T_w)-\alpha_2A_2(T_w-T_p),\\
        V_p\rho_pC_{pp}\dot T_p&=\alpha_2A_2(T_w-T_p)-\alpha_eA_e(T_p-T_e),

    with the heating power :math:`Q(u)=Q_M[u-\sin(2\pi u)/(2\pi)]`, a static
    nonlinearity of the control signal :math:`u\in[0,1]`. Disturbances: flow
    rate :math:`F` (l/h), inlet temperature :math:`T_{in}` and ambient
    temperature :math:`T_e` (°C). Output: outlet water temperature. Time
    unit: second; sampling time 2 s.

    The maximal power :math:`Q_M` is not printed in the book; with
    :math:`Q_M=2017` W the steady states of this simulator coincide (to
    machine precision) with the 35 steady states that the original Simulink
    model of the 2003 book produced (``stacgen.m``, stored in
    :func:`fuzzymbc.datasets.load_water_heater_steady_states`), which
    confirms that the eight-cell discretization is the one of the book. The
    laboratory rig itself is not available: all water-heater results of this
    package are simulation results.
    """

    dt = 2.0
    input_names = ["u"]
    output_names = ["T_out"]
    disturbance_names = ["F", "T_in", "T_e"]

    def __init__(self, x0=None, n_cells=8, Q_max=None):
        self.n = int(n_cells)
        p = dict(rho_h=3650.0, cp_h=1047.0, A_h=2.41e-2, V_h=4.82e-5, alpha1=316.3,
                 rho_w=1000.0, cp_w=4186.0, V_w=1.16e-4, alpha2=1196.1,
                 rho_p=7850.0, cp_p=502.0, A_p=4.46e-2, V_p=7.37e-5, A_e=5.36e-2, alpha_e=1015.9)
        self.p = p
        self.Q_max = _WH_QMAX if Q_max is None else float(Q_max)
        self.u0 = np.array([0.5])
        self.d0 = np.array([70.0, 11.8, 21.6])
        self.u_min, self.u_max = np.array([0.0]), np.array([1.0])
        n = self.n
        self._ch = p["V_h"] * p["rho_h"] * p["cp_h"] / n
        self._cw = p["V_w"] * p["rho_w"] * p["cp_w"] / n
        self._cp = p["V_p"] * p["rho_p"] * p["cp_p"] / n
        self._k1 = p["alpha1"] * p["A_h"] / n
        self._k2 = p["alpha2"] * p["A_p"] / n
        self._ke = p["alpha_e"] * p["A_e"] / n
        super().__init__(x0)

    def heating_power(self, u):
        u = np.clip(np.asarray(u, float), 0.0, 1.0)
        return self.Q_max * (u - np.sin(2 * np.pi * u) / (2 * np.pi))

    def initial_state(self):
        return self.steady_state_state(self.u0, self.d0)

    def x_nominal(self):
        return np.full(3 * self.n, 20.0)

    def _matrices(self, d):
        """Linear system :math:`\\dot x = M x + b(u)`; the model is linear in the state."""
        n = self.n
        F, Tin, Te = float(d[0]), float(d[1]), float(d[2])
        m = F / 3600.0 / 1000.0 * self.p["rho_w"] * self.p["cp_w"]     # W/K
        M = np.zeros((3 * n, 3 * n))
        b = np.zeros(3 * n)
        h, w, pp = np.arange(n), n + np.arange(n), 2 * n + np.arange(n)
        M[h, h] = -self._k1 / self._ch
        M[h, w] = self._k1 / self._ch
        M[w, h] = self._k1 / self._cw
        M[w, w] = -(self._k1 + self._k2 + m) / self._cw
        M[w, pp] = self._k2 / self._cw
        M[w[1:], w[:-1]] = m / self._cw
        b[w[0]] = m * Tin / self._cw
        M[pp, w] = self._k2 / self._cp
        M[pp, pp] = -(self._k2 + self._ke) / self._cp
        b[pp] = self._ke * Te / self._cp
        return M, b

    def rhs(self, t, x, u, d):
        M, b = self._matrices(d)
        q = np.zeros(3 * self.n)
        q[:self.n] = self.heating_power(u[0]) / self.n / self._ch
        return M @ x + b + q

    def _jac(self, t, x, u, d):
        return self._matrices(d)[0]

    def steady_state_state(self, u=None, d=None, x_guess=None):
        u = self.u0 if u is None else np.atleast_1d(u)
        d = self.d0 if d is None else np.atleast_1d(d)
        M, b = self._matrices(d)
        q = np.zeros(3 * self.n)
        q[:self.n] = self.heating_power(u[0]) / self.n / self._ch
        return np.linalg.solve(M, -(b + q))

    def output(self, x, d=None):
        return np.array([x[2 * self.n - 1]])

    def step(self, u, d=None):
        """Exact zero-order-hold discretization (the model is linear in the state)."""
        from scipy.linalg import expm

        u = self.clip_input(u)
        d = self.d0 if d is None else np.atleast_1d(np.asarray(d, float))
        M, b = self._matrices(d)
        q = np.zeros(3 * self.n)
        q[:self.n] = self.heating_power(u[0]) / self.n / self._ch
        key = tuple(np.round(d, 12))
        cache = getattr(self, "_disc", {})
        if key not in cache:
            nx = 3 * self.n
            E = expm(np.block([[M, np.eye(nx)], [np.zeros((nx, 2 * nx))]]) * self.dt)
            cache[key] = (E[:nx, :nx], E[:nx, nx:])
            self._disc = cache
        Ad, Bd = cache[key]
        self.x = Ad @ self.x + Bd @ (b + q)
        self.t += self.dt
        return self.output(self.x, d)


# Q_M calibrated against the steady states of the original Simulink model (see tests)
_WH_QMAX = 2017.0


# ------------------------------------------------------------ distillation
class DistillationColumn(Process):
    r"""Skogestad's binary distillation column "A" in LV configuration (Appendix A.3).

    41 stages (reboiler = stage 1, condenser = stage 41, feed at stage 21),
    relative volatility 1.5, constant molar flows, linearized liquid dynamics
    (:math:`\tau_L=0.063` min), no vapor holdup. The condenser and reboiler
    levels are stabilized by P controllers (:math:`K_c=10`) on :math:`D` and
    :math:`B`. Inputs: reflux :math:`L` and boilup :math:`V` (kmol/min);
    disturbances: feed rate :math:`F` and composition :math:`z_F`; outputs:
    top impurity :math:`y_1=1-x_D` and bottom impurity :math:`y_2=x_B`. Time
    unit: minute. Port of Skogestad's MATLAB model ``colamod.m``.
    """

    dt = 2.0
    time_unit = "min"
    stiff = True
    input_names = ["L", "V"]
    output_names = ["1 - x_D", "x_B"]
    disturbance_names = ["F", "z_F"]

    def __init__(self, x0=None, NT=41, NF=21, alpha=1.5, taul=0.063, lam=0.0, KcB=10.0, KcD=10.0,
                 dt=2.0):
        self.NT, self.NF, self.alpha, self.taul, self.lam = NT, NF, alpha, taul, lam
        self.KcB, self.KcD = KcB, KcD
        self.M0 = 0.5
        self.L0, self.V0 = 2.70629, 3.20629
        self.F0, self.qF0 = 1.0, 1.0
        self.L0b = self.L0 + self.qF0 * self.F0
        self.dt = dt
        self.u0 = np.array([self.L0, self.V0])
        self.d0 = np.array([1.0, 0.5])
        self.u_min, self.u_max = np.array([0.5, 0.5]), np.array([6.0, 6.0])
        super().__init__(x0)

    def x_nominal(self):
        return np.concatenate([np.linspace(0.01, 0.99, self.NT), np.full(self.NT, 0.5)])

    def initial_state(self):
        return self.steady_state_state(self.u0, self.d0)

    def rhs(self, t, X, u, d):
        X = np.asarray(X, float)
        vec = X.ndim == 2
        X = X if vec else X[:, None]
        NT, NF = self.NT, self.NF
        x, M = X[:NT], X[NT:]
        LT, VB = float(u[0]), float(u[1])
        F, zF = float(d[0]), float(d[1])
        qF = 1.0
        D = 0.5 + (M[NT - 1] - 0.5) * self.KcD
        B = 0.5 + (M[0] - 0.5) * self.KcB
        y = self.alpha * x[:NT - 1] / (1 + (self.alpha - 1) * x[:NT - 1])
        V = np.full((NT - 1, X.shape[1]), VB)
        V[NF - 1:] += (1 - qF) * F
        L = np.zeros((NT, X.shape[1]))
        i = np.arange(1, NF)
        L[i] = self.L0b + (M[i] - self.M0) / self.taul + self.lam * (V[i - 1] - self.V0)
        i = np.arange(NF, NT - 1)
        L[i] = self.L0 + (M[i] - self.M0) / self.taul + self.lam * (V[i - 1] - self.V0)
        L[NT - 1] = LT
        dM = np.zeros_like(M)
        dMx = np.zeros_like(M)
        i = np.arange(1, NT - 1)
        dM[i] = L[i + 1] - L[i] + V[i - 1] - V[i]
        dMx[i] = L[i + 1] * x[i + 1] - L[i] * x[i] + V[i - 1] * y[i - 1] - V[i] * y[i]
        dM[NF - 1] += F
        dMx[NF - 1] += F * zF
        dM[0] = L[1] - V[0] - B
        dMx[0] = L[1] * x[1] - V[0] * y[0] - B * x[0]
        dM[NT - 1] = V[NT - 2] - LT - D
        dMx[NT - 1] = V[NT - 2] * y[NT - 2] - LT * x[NT - 1] - D * x[NT - 1]
        dx = (dMx - x * dM) / M
        out = np.vstack([dx, dM])
        return out if vec else out[:, 0]

    def steady_state_state(self, u=None, d=None, x_guess=None):
        from scipy.integrate import solve_ivp
        from scipy.optimize import root

        u = self.u0 if u is None else np.atleast_1d(u)
        d = self.d0 if d is None else np.atleast_1d(d)
        x = self.x_nominal() if x_guess is None else np.asarray(x_guess, float)
        sol = solve_ivp(lambda t, z: self.rhs(t, z, u, d), (0, 2000.0), x, method="BDF", rtol=1e-8,
                        atol=1e-11, vectorized=True)
        r = root(lambda z: self.rhs(0, z, u, d), sol.y[:, -1], method="hybr", tol=1e-13)
        return r.x if r.success else sol.y[:, -1]

    def step(self, u, d=None):
        from scipy.integrate import solve_ivp

        u = self.clip_input(u)
        d = self.d0 if d is None else np.atleast_1d(np.asarray(d, float))
        sol = solve_ivp(lambda t, z: self.rhs(t, z, u, d), (0.0, self.dt), self.x, method="BDF",
                        rtol=1e-7, atol=1e-10, vectorized=True)
        self.x = sol.y[:, -1]
        self.t += self.dt
        return self.output(self.x, d)

    def output(self, x, d=None):
        return np.array([1.0 - x[self.NT - 1], x[0]])


# ------------------------------------------------------------- level tank
class LiquidLevelTank(Process):
    r"""Liquid level rig of Appendix A.4: :math:`A\,dh/dt=F-c\sqrt h`.

    :math:`A=10\ \mathrm{cm}^2`, :math:`c=1`, level :math:`h\in[0,100]` cm
    (the tank overflows at ``h_max`` = 100 cm), inflow :math:`F\in[0,15]`;
    sampling time 10 s.
    """

    dt = 10.0
    input_names = ["F"]
    output_names = ["h"]

    def __init__(self, x0=None, area=10.0, c=1.0, dt=10.0, h_max=100.0):
        self.area, self.c, self.dt, self.h_max = area, c, dt, h_max
        self.u0 = np.array([np.sqrt(50.0) * c])
        self.u_min, self.u_max = np.array([0.0]), np.array([15.0])
        super().__init__(x0)

    def initial_state(self):
        return np.array([50.0])

    def rhs(self, t, x, u, d):
        dh = (float(u[0]) - self.c * np.sqrt(max(x[0], 0.0))) / self.area
        if x[0] >= self.h_max and dh > 0:        # overflow
            dh = 0.0
        return np.array([dh])

    def step(self, u, d=None):
        y = super().step(u, d)
        self.x = np.minimum(self.x, self.h_max)
        return np.minimum(y, self.h_max)

    def output(self, x, d=None):
        return np.array([min(x[0], self.h_max)])

    def steady_state_state(self, u=None, d=None, x_guess=None):
        u = self.u0 if u is None else np.atleast_1d(u)
        return np.array([min((float(u[0]) / self.c) ** 2, self.h_max)])


class TwoTankSystem(Process):
    r"""Two tanks in series with square-root outflows (input: inflow; output: lower level).

    :math:`A_1\dot h_1=F-c_1\sqrt{h_1}`, :math:`A_2\dot h_2=c_1\sqrt{h_1}-c_2\sqrt{h_2}`.
    A second-order nonlinear plant with an unmeasured state, used as the
    simulated counterpart of the book's laboratory rig (Examples 4.6, 5.9).
    Levels in percent of the tank height; sampling time 2.5 s.
    """

    dt = 2.5
    input_names = ["F"]
    output_names = ["h2"]

    def __init__(self, x0=None, A1=30.0, A2=30.0, c1=2.0, c2=2.0, dt=2.5):
        self.A1, self.A2, self.c1, self.c2, self.dt = A1, A2, c1, c2, dt
        self.u0 = np.array([2.0 * np.sqrt(40.0)])
        self.u_min, self.u_max = np.array([0.0]), np.array([20.0])
        super().__init__(x0)

    def initial_state(self):
        return self.steady_state_state(self.u0)

    def rhs(self, t, x, u, d):
        q1 = self.c1 * np.sqrt(max(x[0], 0.0))
        q2 = self.c2 * np.sqrt(max(x[1], 0.0))
        return np.array([(float(u[0]) - q1) / self.A1, (q1 - q2) / self.A2])

    def steady_state_state(self, u=None, d=None, x_guess=None):
        F = float((self.u0 if u is None else np.atleast_1d(u))[0])
        return np.array([(F / self.c1) ** 2, (F / self.c2) ** 2])

    def output(self, x, d=None):
        return np.array([x[1]])


# -------------------------------------------------------------- Hammerstein
class HammersteinSystem(DiscreteProcess):
    r"""First-order Hammerstein system of Examples 3.2, 4.2 and 5.3.

    :math:`y(k+1)=a_1y(k)+b_1f(u(k))`, :math:`f(u)=3u^2-5u+6`, :math:`a_1=0.9`,
    :math:`b_1=0.1` (unit static gain of the linear part).
    """

    dt = 1.0

    def __init__(self, x0=None, a1=0.9, b1=0.1):
        self.a1, self.b1 = a1, b1
        self.u0 = np.array([1.5])
        self.u_min, self.u_max = np.array([1.0]), np.array([2.0])
        super().__init__(x0)

    @staticmethod
    def static(u):
        u = np.asarray(u, float)
        return 3 * u**2 - 5 * u + 6

    def initial_state(self):
        return np.array([float(self.static(self.u0[0]))])

    def update(self, x, u, d):
        return np.array([self.a1 * x[0] + self.b1 * float(self.static(u[0]))])

    def output(self, x, d=None):
        return np.array([x[0]])
