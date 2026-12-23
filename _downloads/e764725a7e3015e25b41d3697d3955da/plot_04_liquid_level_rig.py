r"""
Grey-box identification of a liquid level process from measured data (book Examples 4.5–4.6)
============================================================================================

The laboratory rig consists of two cascaded tanks; the level of the lower
tank is modeled by a TS model with six rules on :math:`y(k)` and
second-order local models (sampling time 2.5 s),

.. math::
    R_i:\ \text{if } y(k) \text{ is } A_i \text{ then } y(k+1)=a_1^iy(k)+a_2^iy(k-1)+b_1^iu(k)+c^i .

The data are **measurements** of the rig (1400 samples), distributed with
the 2003 book. Three estimates are compared on three measured step
responses that were *not* used for identification:

1. unconstrained global least squares;
2. constrained: every local model stable, gains in :math:`[0, 2.5]`;
3. constrained additionally by settling-time intervals that grow with the
   level (prior knowledge from the linearized first-principles model,
   :math:`K\propto\sqrt h`, :math:`T\propto\sqrt h`, Example 4.5).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import arx_constraints, estimate_consequents
from fuzzymbc.datasets import load_liquid_level_rig
from fuzzymbc.membership import Partition
from fuzzymbc.plotting import PALETTE, tag_data_source

data = load_liquid_level_rig()
X, Y = data.regressors, data.target  # [y(k), y(k-1), u(k), 1] -> y(k+1)
part = Partition.ruspini(data.cores, name="y(k)")
B = part.membership(
    X[:, 0]
)  # identical to data.firing (the book's partition)
assert np.allclose(
    B / B.sum(1, keepdims=True),
    data.firing / data.firing.sum(1, keepdims=True),
)

# [snippet:constraints]
n_rules, Ts = 6, 2.5
free = estimate_consequents(B, X, Y, "global")
c1 = arx_constraints(
    n_rules, na=2, nb=1, stable=True, gain=(0.0, 2.5), sign_pattern=True
)
cons1 = estimate_consequents(B, X, Y, "global", constraints=c1)
c2 = arx_constraints(
    n_rules,
    na=2,
    nb=1,
    stable=True,
    gain=(0.0, 2.5),
    sign_pattern=True,
    settling=([15, 40, 60, 70, 80, 80], [30, 60, 100, 120, 140, 140], Ts),
)
cons2 = estimate_consequents(B, X, Y, "global", constraints=c2)
# [/snippet:constraints]


def step_response(theta, level, n=49):
    """Unit-step response of the local model interpolated at the given level (MATLAB stepf.m)."""
    w = part.membership([level])[0]
    a1, a2, b1 = (theta[:, j, 0] @ w for j in range(3))
    g = np.zeros(n)
    for k in range(1, n):
        g[k] = a1 * g[k - 1] + (a2 * g[k - 2] if k > 1 else 0.0) + b1
    return g


labels = ["unconstrained", "stable, gain bounds", "+ settling time"]
fig, axes = plt.subplots(3, 1, figsize=(7.5, 6.6), sharex=True)
errors = np.zeros((3, 3))
t = np.arange(49) * Ts
for r, (lev, meas) in enumerate(zip(data.step_levels, data.steps)):
    meas = meas[2 : 2 + 49]
    axes[r].plot(
        t,
        100 * lev + meas,
        ".",
        color="black",
        ms=4,
        label="measured step response",
    )
    for j, th in enumerate([free, cons1, cons2]):
        g = step_response(th, lev)
        errors[r, j] = np.sqrt(np.mean((g - meas) ** 2))
        axes[r].step(
            t,
            100 * lev + g,
            where="post",
            color=PALETTE[j],
            ls=["--", "-.", "-"][j],
            label=labels[j],
        )
    axes[r].set_ylabel("level [%]")
    tag_data_source(axes[r], measured=True, loc="lower right")
axes[0].legend(fontsize=7, frameon=False, loc="upper left")
axes[-1].set_xlabel("time [s]")
fig.tight_layout()
print(
    "RMSE of the step responses (rows: levels, columns: estimates)\n",
    errors.round(3),
)
print(
    "constraint violations:",
    c1.violation(free[:, :, 0].ravel()),
    c1.violation(cons1[:, :, 0].ravel()),
)
RESULTS = {"ex46_step_rmse": errors.round(4).tolist()}
