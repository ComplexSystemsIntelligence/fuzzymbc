r"""
Recursive least squares and forgetting
======================================

The parameters of a first-order process :math:`y(k)=a\,y(k-1)+b\,u(k-1)+e(k)`
are estimated sample by sample with recursive least squares (RLS). At
:math:`k=400` the gain of the process doubles (:math:`b` from 0.2 to 0.4).
Without forgetting (:math:`\lambda=1`) the estimator weighs the old data as much
as the new ones and adapts only slowly; with the forgetting factor
:math:`\lambda=0.98` it effectively remembers the last :math:`1/(1-\lambda)=50`
samples and follows the change, at the price of noisier estimates.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.identify import recursive_least_squares
from fuzzymbc.plotting import PALETTE

rng = np.random.default_rng(6)
n = 800
u = np.repeat(rng.uniform(-1, 1, n // 20), 20)
b_true = np.where(np.arange(n) < 400, 0.2, 0.4)
y = np.zeros(n)
for k in range(1, n):
    y[k] = (
        0.8 * y[k - 1] + b_true[k] * u[k - 1] + 0.01 * rng.standard_normal()
    )

# [snippet:rls]
Phi = np.column_stack([y[:-1], u[:-1]])  # [y(k-1), u(k-1)]
t = y[1:]
history = {}
for lam in (1.0, 0.98):
    theta, P = np.zeros(2), 1e4 * np.eye(2)
    est = []
    for phi, tk in zip(Phi, t):  # one update per sample
        Pphi = P @ phi
        gain = Pphi / (lam + phi @ Pphi)
        theta = theta + gain * (tk - phi @ theta)
        P = (P - np.outer(gain, Pphi)) / lam
        est.append(theta.copy())
    history[lam] = np.array(est)
    ref, _ = recursive_least_squares(
        Phi, t, forgetting=lam, theta0=np.zeros(2), P0=1e4
    )
    print(
        f"lambda={lam}: a={theta[0]:.3f}, b={theta[1]:.3f}, "
        f"package: {np.round(ref, 3)}"
    )
# [/snippet:rls]

fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharex=True)
k = np.arange(1, n)
for j, (name, idx, true) in enumerate(
    (("a", 0, np.full(n - 1, 0.8)), ("b", 1, b_true[1:]))
):
    ax = axes[j]
    ax.plot(k, true, color="black", lw=2.0, alpha=0.3, label="true")
    for i, lam in enumerate((1.0, 0.98)):
        ax.plot(
            k,
            history[lam][:, idx],
            color=PALETTE[i],
            lw=1.1,
            label=f"RLS, λ = {lam}",
        )
    ax.set_ylim(0, 1 if name == "a" else 0.6)
    ax.set_xlabel("k")
    ax.set_title(f"({'ab'[j]}) estimate of {name}", fontsize=9)
    ax.legend(fontsize=7)
fig.tight_layout()

RESULTS = {
    "rls_b_end_1": float(history[1.0][-1, 1]),
    "rls_b_end_098": float(history[0.98][-1, 1]),
}
