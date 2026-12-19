r"""
Least-squares estimation of a linear ARX model (book Example 4.1)
=================================================================

The consequent identification of TS models rests on linear least squares.
For a linear ARX model :math:`y(k)=\boldsymbol\theta^T\mathbf x(k)` with
:math:`\mathbf x(k)=[y(k-1),\dots,y(k-n_a),u(k-n_k),\dots,1]^T` the quadratic
criterion has the explicit minimizer
:math:`\hat{\boldsymbol\theta}=(\mathbf X^T\mathbf X)^{-1}\mathbf X^T\mathbf y`;
one Gauss–Newton step with unit step size from any starting point lands on
it. A local linear model of the two-tank process (Appendix-style simulator)
is identified around an operating point and compared with the analytic
linearization of the process.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import ARXModel, make_regressors
from fuzzymbc.plotting import PALETTE, tag_data_source
from fuzzymbc.processes import TwoTankSystem

plant = TwoTankSystem()
rng = np.random.default_rng(0)
u = plant.u0[0] + np.repeat(
    rng.uniform(-0.3, 0.3, 40), 80
)  # small excitation around 40 %
y = plant.simulate(u)[:, 0]
# [snippet:ls]
Phi, target, lag = make_regressors(y, u, na=2, nb=1, nk=1)
X = np.column_stack([Phi, np.ones(len(Phi))])
theta = np.linalg.solve(X.T @ X, X.T @ target[:, 0])
arx = ARXModel(A=theta[:2], B=theta[2:3], c=theta[3], nk=1)
# one Gauss-Newton step from an arbitrary point gives the same estimate
theta0 = rng.normal(size=4)
theta_gn = theta0 + np.linalg.solve(
    X.T @ X, X.T @ (target[:, 0] - X @ theta0)
)
print(
    "theta =",
    np.round(theta, 5),
    " |GN - LS| =",
    float(np.max(np.abs(theta_gn - theta))),
)
print("static gain of the ARX model:", float(arx.dcgain[0, 0]))
# [/snippet:ls]
# linearization of the process at the operating point: K = dh2/dF = 2 F / c2^2
K_true = 2 * plant.u0[0] / plant.c2**2
print("static gain from first principles:", K_true)

t = np.arange(len(u)) * plant.dt
fig, ax = plt.subplots(figsize=(8, 2.8))
ax.plot(t, y, color="black", lw=1.0, label="process")
ax.plot(
    t,
    arx.simulate(u, y0=y[0], u0=u[0])[:, 0],
    color=PALETTE[0],
    ls="--",
    label="ARX model (free run)",
)
ax.set_xlabel("time [s]")
ax.set_ylabel("$h_2$ [%]")
ax.legend(fontsize=8, frameon=False)
tag_data_source(ax, measured=False, loc="lower right")
fig.tight_layout()
RESULTS = {"ex41_gain": float(arx.dcgain[0, 0]), "ex41_gain_true": K_true}
