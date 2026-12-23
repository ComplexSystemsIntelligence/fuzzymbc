> Fuzzy model identification and fuzzy model-based control: Takagi-Sugeno, MMF, HFCM and fuzzy Hammerstein models, prior-knowledge constraints, local/global identification, inverse control, GPC/MPC, nonlinear and multivariable MPC.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/

# fuzzymbc: fuzzy model based control in Python

![fuzzymbc](https://complexsystemsintelligence.github.io/fuzzymbc/_images/banner.png)

**fuzzymbc** identifies fuzzy models of nonlinear dynamical systems from data and process knowledge and uses them for control. It is the Python successor of the MATLAB programs of *Fuzzy Model Identification for Control* (Birkhäuser, 2003), builds on `fuzzyclust` for clustering-based identification and on OSQP, python-control and CVXPY for optimization and analysis.

Fuzzy models

Takagi–Sugeno models on grids or clusters, Delaunay-based MMF models, local, global and combined consequent estimation.

[fuzzymbc.ts](https://complexsystemsintelligence.github.io/fuzzymbc/api/ts.html)

Dynamic models

Fuzzy NARX, hybrid fuzzy convolution (Wiener-type) and fuzzy Hammerstein models, MIMO models, steady-state analysis.

[fuzzymbc.dynamic](https://complexsystemsintelligence.github.io/fuzzymbc/api/dynamic.html)

Prior knowledge

Stability, gain, settling-time, steady-state, sign and monotonicity constraints solved as quadratic programs; recursive estimation.

[fuzzymbc.identify](https://complexsystemsintelligence.github.io/fuzzymbc/api/identify.html)

Structure and online learning

OLS regressor selection, model order, evolving TS (eTS/eTS+), gradient-trained TSK (MBGD-RDA).

[fuzzymbc.identify](https://complexsystemsintelligence.github.io/fuzzymbc/api/identify.html)

Model-based control

Inverse-model control, PCC, fuzzy GPC with LPV or Taylor linearization, nonlinear MPC, multivariable MPC, FH-MPC, adaptive MPC.

[fuzzymbc.control](https://complexsystemsintelligence.github.io/fuzzymbc/api/control.html)

Stability and PDC

Rule poles, common quadratic Lyapunov functions and parallel distributed compensation designed by LMIs.

[fuzzymbc.analysis](https://complexsystemsintelligence.github.io/fuzzymbc/api/analysis.html)

## Quick start

[![DOI 10.5281/zenodo.25443438](https://zenodo.org/badge/DOI/10.5281/zenodo.25443438.svg)](https://doi.org/10.5281/zenodo.25443438)[![PyPI](https://img.shields.io/pypi/v/fuzzymbc.svg)](https://pypi.org/project/fuzzymbc/)

```bash
pip install fuzzymbc
# with CVXPY for PDC design: pip install "fuzzymbc[lmi]"

```

```python
import numpy as np
from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.control import FuzzyMPC, simulate_closed_loop
from fuzzymbc.processes import HammersteinSystem

plant = HammersteinSystem()
u = np.repeat(np.random.default_rng(0).uniform(1, 2, 60), 10)
y = plant.simulate(u)[:, 0]

model = FuzzyNARX(TSModel(n_sets=5), na=1, nb=1).fit(u, y)
mpc = FuzzyMPC(model, hp2=10, hc=2, lam=0.1, u_min=1, u_max=2,
               linearization="taylor", strategy="linearized")
r = np.repeat([5.0, 6.0, 4.6, 7.0], 100)
result = simulate_closed_loop(plant, mpc, r, u0=[1.5])
print(result.ise)

```

## Where to go next

- [Installation](https://complexsystemsintelligence.github.io/fuzzymbc/installation.html): requirements and optional extras.

- [Gallery of examples](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/index.html): the **example gallery**: every example of the first edition and the new methods, one runnable script each.

- [The book](https://complexsystemsintelligence.github.io/fuzzymbc/book.html): the **book***Fuzzy Model Identification for Control* (second edition): online, PDF and EPUB.

- [API reference](https://complexsystemsintelligence.github.io/fuzzymbc/api/index.html): the API reference.

- [Migrating from the MATLAB programs](https://complexsystemsintelligence.github.io/fuzzymbc/migration.html): coming from the MATLAB programs.
