r"""
Stable rules, unstable fuzzy model
==================================

Two local models :math:`\mathbf x(k+1)=\mathbf F_i\mathbf x(k)` are both
stable (spectral radius 0.9), but the fuzzy model that blends them with equal
weights, :math:`\mathbf F=0.5\mathbf F_1+0.5\mathbf F_2`, is unstable, and so
is the model that switches between them. Stability of the rules is not
stability of the model. A common quadratic Lyapunov function does not exist
for this pair; for a second pair it does, and it proves stability for every
weighting of the rules.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.analysis import common_lyapunov
from fuzzymbc.plotting import PALETTE

# [snippet:pair]
F1 = np.array([[0.9, 0.0], [1.6, 0.2]])
F2 = np.array([[0.2, 1.6], [0.0, 0.9]])
rho = lambda F: np.max(np.abs(np.linalg.eigvals(F)))  # spectral radius
print(f"rho(F1) = {rho(F1):.2f}, rho(F2) = {rho(F2):.2f}")
print(f"rho(0.5 F1 + 0.5 F2) = {rho(0.5 * F1 + 0.5 * F2):.2f}")
x = {"rule 1 only": [np.ones(2)], "rule 2 only": [np.ones(2)],
     "blend 0.5/0.5": [np.ones(2)]}
for k in range(30):
    x["rule 1 only"].append(F1 @ x["rule 1 only"][-1])
    x["rule 2 only"].append(F2 @ x["rule 2 only"][-1])
    x["blend 0.5/0.5"].append((0.5 * F1 + 0.5 * F2) @ x["blend 0.5/0.5"][-1])
print("common Lyapunov function:", common_lyapunov([F1, F2]) is not None)
# [/snippet:pair]

# [snippet:lyapunov]
F3 = np.array([[0.5, 0.0], [0.3, 0.8]])
F4 = np.array([[0.6, 0.2], [0.0, 0.7]])
P = common_lyapunov([F3, F4])
print("P =", np.round(P, 3))
for F in (F3, F4):  # F^T P F - P must be negative definite
    print(np.round(np.linalg.eigvalsh(F.T @ P @ F - P), 4))
# [/snippet:lyapunov]

fig, ax = plt.subplots(figsize=(6, 3))
for j, (name, xs) in enumerate(x.items()):
    ax.semilogy(np.linalg.norm(np.array(xs), axis=1), color=PALETTE[j],
                lw=1.4, label=name)
ax.set_xlabel("k")
ax.set_ylabel(r"$\|\mathbf{x}(k)\|$")
ax.legend(fontsize=7)
fig.tight_layout()

RESULTS = {
    "pdc0_rho1": float(rho(F1)),
    "pdc0_rho_blend": float(rho(0.5 * F1 + 0.5 * F2)),
    "pdc0_lyap": "found" if common_lyapunov([F1, F2]) is not None else "not found",
    "pdc0_lyap2": "found" if P is not None else "not found",
}
