r"""
Model order selection by false nearest neighbors (Feil, Abonyi & Szeifert 2004)
===============================================================================

Before rules are designed, the regressors must be chosen. The false nearest
neighbor (FNN) test checks whether points that are close in the regressor
space stay close in the output; the clustering-based threshold of Feil et
al. (*J. Process Control* 14 (2004) 593–602) estimates the local gain of the
unknown function from a Gath–Geva clustering, so the test needs no tuning.
The percentage of false neighbors is tabulated for :math:`n_a,n_b\le3` for the
two-tank process (true structure: second order, :math:`n_a=2,\ n_b=1`,
sampling time 10 s). The test needs a rich excitation: with an input that
is held for many samples, input lags become nearly collinear and short FIR
structures pass the test as well.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.identify import select_model_order
from fuzzymbc.processes import TwoTankSystem

plant = TwoTankSystem(dt=10.0)
rng = np.random.default_rng(1)
u = rng.uniform(3, 18, 800)              # a new random level every sample: rich excitation
y = plant.simulate(u)[:, 0]
# [snippet:order]
res = select_model_order(u, y, max_na=3, max_nb=3, random_state=0)
print(res.table.round(1))
print("selected orders: n_a =", res.n_a, ", n_b =", res.n_b)
# [/snippet:order]

tab = res.table
fig, ax = plt.subplots(figsize=(4.8, 3.6))
if tab is not None:
    im = ax.imshow(np.asarray(tab, float), cmap="Blues_r", origin="upper")
    for (i, j), v in np.ndenumerate(np.asarray(tab, float)):
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8)
    ax.set_xticks(range(tab.shape[1]))
    ax.set_xticklabels(tab.columns)
    ax.set_yticks(range(tab.shape[0]))
    ax.set_yticklabels(tab.index)
    ax.set_title("false nearest neighbors [%]", fontsize=9)
fig.tight_layout()
RESULTS = {"ex_order": [int(res.n_a), int(res.n_b)]}
