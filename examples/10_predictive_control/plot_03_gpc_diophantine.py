r"""
The GPC predictor from the Diophantine equation
===============================================

Generalized predictive control (Clarke, Mohtadi and Tuffs 1987) describes the
process by a CARIMA model,
:math:`A(q^{-1})y(k)=B(q^{-1})u(k-1)+e(k)/\Delta`, whose integrated noise
gives the controller integral action. The :math:`j`-step predictor follows
from the Diophantine equation :math:`1=E_j(q^{-1})\tilde A(q^{-1})+q^{-j}F_j(q^{-1})`
with :math:`\tilde A=\Delta A`. The example solves it recursively for a
first-order process, checks that the coefficients of :math:`G_j=E_jB` are the
step response of the model (the dynamic matrix), computes the unconstrained
GPC law and shows in closed loop that a constant load disturbance leaves no
offset. The same controller is obtained from :class:`~fuzzymbc.control.LinearMPC`
with ``disturbance="equation"``.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import ARXModel
from fuzzymbc.control import LinearMPC
from fuzzymbc.plotting import PALETTE

a, b = 0.8, 0.4  # y(k) = a y(k-1) + b u(k-1)
Hp, Hc, lam = 10, 2, 0.1

# [snippet:diophantine]
At = np.array([1.0, -(1 + a), a])  # A~ = (1 - q^-1)(1 - a q^-1)
E, F = [np.array([1.0])], [-At[1:]]  # j = 1: E_1 = 1, F_1 = q (1 - A~)
for j in range(1, Hp):
    f0 = F[-1][0]
    E.append(np.r_[E[-1], f0])  # E_{j+1} = E_j + f_{j,0} q^-j
    F.append(np.r_[F[-1][1:], 0.0] - f0 * At[1:])  # F_{j+1}
# G_j = E_j B with B = b: its coefficients are the step response
S = b * E[-1]
S_model = b * (1 - a ** np.arange(1, Hp + 1)) / (1 - a)
print("coefficients of G_j:   ", np.round(S[:5], 4))
print("step response of model:", np.round(S_model[:5], 4))
# dynamic matrix and the gain of the unconstrained GPC (first row)
Theta = np.array(
    [[S[j - i] if j >= i else 0.0 for i in range(Hc)] for j in range(Hp)]
)
K = np.linalg.solve(Theta.T @ Theta + lam * np.eye(Hc), Theta.T)[0]
# [/snippet:diophantine]

# [snippet:loop]
n = 80
r = np.ones(n)
d = np.where(np.arange(n) >= 40, -0.5, 0.0)  # load step at the input
y, u = np.zeros(n + 1), np.zeros(n)
for k in range(1, n):
    # free response p_j = F_j y(k): the predictor with no further moves
    p = np.array([Fj[0] * y[k] + Fj[1] * y[k - 1] for Fj in F])
    u[k] = u[k - 1] + K @ (r[k] - p)
    y[k + 1] = a * y[k] + b * (u[k] + d[k])
print(f"output before the load step {y[39]:.4f}, at the end {y[n]:.4f}")
# [/snippet:loop]

# [snippet:pkg]
arx = ARXModel(A=np.array([[[a]]]), B=np.array([[[b]]]), c=np.zeros(1))
mpc = LinearMPC(arx, hp2=Hp, hc=Hc, lam=lam, disturbance="equation")
mpc.reset(np.zeros(1), np.zeros(1))
y2, u2 = np.zeros(n + 1), np.zeros(n)
for k in range(1, n):
    u2[k] = mpc.step(np.ones((mpc.preview, 1)), y2[k : k + 1])[0]
    y2[k + 1] = a * y2[k] + b * (u2[k] + d[k])
print("largest difference of the inputs:", np.abs(u2 - u).max())
# [/snippet:pkg]

t = np.arange(n + 1)
fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
axes[0].plot(
    np.arange(1, Hp + 1),
    S_model,
    "o-",
    color=PALETTE[0],
    label="step response of the model",
)
axes[0].plot(
    np.arange(1, Hp + 1),
    S,
    "x",
    color=PALETTE[1],
    ms=9,
    label="coefficients of $G_j=E_jB$",
)
axes[0].set_xlabel("j")
axes[0].legend(fontsize=7)
axes[0].set_title("(a) the predictor gives the dynamic matrix", fontsize=9)
axes[1].plot(t, y, color=PALETTE[0], label="y")
axes[1].step(np.arange(n), u, where="post", color=PALETTE[1], label="u")
axes[1].axvline(40, color="gray", ls=":", lw=0.8)
axes[1].text(41, 0.2, "load step", fontsize=7)
axes[1].set_xlabel("k")
axes[1].legend(fontsize=7)
axes[1].set_title("(b) GPC rejects a load step without offset", fontsize=9)
fig.tight_layout()

RESULTS = {
    "gpc_s_err": float(np.max(np.abs(S - S_model))),
    "gpc_y_end": float(y[n]),
    "gpc_y_before": float(y[39]),
    "gpc_k0": float(K[0]),
    "gpc_pkg_diff": float(np.abs(u2 - u).max()),
}
