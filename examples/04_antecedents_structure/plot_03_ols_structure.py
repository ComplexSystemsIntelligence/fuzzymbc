r"""
Regressor and rule selection by orthogonal least squares (book Section 4.3)
===========================================================================

Orthogonal least squares (OLS) ranks candidate regressors by their error
reduction ratio (ERR), the fraction of the output variance that each newly
orthogonalized regressor explains (Chen, Billings & Luo 1989). Two uses are
shown on the Box–Jenkins furnace data (measured):

1. selecting the lagged inputs and outputs of a linear ARX model from a pool
   of candidates — the classical delay of three samples appears;
2. ranking the rules of a TS model by the ERR of their weighted regressors
   (:func:`~fuzzymbc.identify.rule_reduction_ols`), which reveals rules that
   can be removed (Abonyi, Roubos, Babuška & Szeifert 2003).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc import TSModel, make_regressors
from fuzzymbc.datasets import load_box_jenkins
from fuzzymbc.dynamic import regressor_names
from fuzzymbc.identify import ols_selection, rule_reduction_ols
from fuzzymbc.plotting import PALETTE

bj = load_box_jenkins()
# [snippet:ols]
Phi, target, lag = make_regressors(bj.y, bj.u, na=4, nb=6, nk=1)
names = regressor_names(4, 6, 1)
ranking = ols_selection(Phi - Phi.mean(0), target[:, 0] - target.mean(), n_select=6, names=names)
print(ranking)
# [/snippet:ols]

# rule ranking of a TS model on the two most important regressors
cols = [names.index(ranking.regressor[0]), names.index(ranking.regressor[1])]
ts = TSModel(n_sets=[3, 3], feature_names=[names[c] for c in cols]).fit(Phi[:, cols], target[:, 0])
rules = rule_reduction_ols(ts, Phi[:, cols], target[:, 0])
print(rules)

fig, axes = plt.subplots(1, 2, figsize=(9, 3))
axes[0].bar(ranking.regressor, ranking["ERR"], color=PALETTE[0])
axes[0].set_yscale("log")
axes[0].set_ylabel("ERR")
axes[0].tick_params(axis="x", rotation=45, labelsize=8)
axes[0].set_title("(a) regressor ranking", fontsize=9)
axes[1].bar([f"R{r}" for r in rules.index], rules["ERR"], color=PALETTE[1])
axes[1].set_yscale("log")
axes[1].set_title("(b) rule ranking", fontsize=9)
fig.tight_layout()
RESULTS = {"ex_ols_first": ranking.regressor.tolist()[:3]}
