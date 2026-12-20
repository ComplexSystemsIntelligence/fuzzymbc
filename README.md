<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/fuzzymbc/main/docs/_static/banner.png" alt="fuzzymbc: fuzzy model based control in Python"></p>

# fuzzymbc: fuzzy model based control in Python

[![tests](https://github.com/ComplexSystemsIntelligence/fuzzymbc/actions/workflows/ci.yml/badge.svg)](https://github.com/ComplexSystemsIntelligence/fuzzymbc/actions/workflows/ci.yml)
[![docs](https://img.shields.io/badge/docs-gallery%20%2B%20API-285780)](https://complexsystemsintelligence.github.io/fuzzymbc)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/ComplexSystemsIntelligence/fuzzymbc/blob/main/LICENSE)
[![PyPI](https://img.shields.io/pypi/v/fuzzymbc.svg)](https://pypi.org/project/fuzzymbc/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25443438.svg)](https://doi.org/10.5281/zenodo.25443438)

**fuzzymbc** identifies fuzzy models of nonlinear dynamical systems from data
*and* process knowledge, and uses them for control. It is the Python successor
of the MATLAB programs of *Fuzzy Model Identification for Control* (J. Abonyi,
Birkhäuser, 2003); the companion book, *Fuzzy Model Identification for Control*,
second edition in Python, reproduces every example of the first edition and adds the methods
developed since. The package is a member of the
[abonyilab](https://www.abonyilab.com) Python toolset: it uses
[fuzzyclust](https://github.com/ComplexSystemsIntelligence/fuzzyclust) for
clustering-based identification, follows the scikit-learn estimator interface,
solves its quadratic programs with OSQP and exports models to
[python-control](https://python-control.readthedocs.io).

How does fuzzymbc compare with other packages for fuzzy model identification and fuzzy control? See [choosing a package](https://complexsystemsintelligence.github.io/fuzzymbc/choosing.html).

| Sub-package | Contents |
|---|---|
| `fuzzymbc.ts`, `fuzzymbc.membership` | Takagi–Sugeno models on Ruspini grids or on clusters (GK, GG, modified GG via fuzzyclust); local, global and combined consequent estimation; Taylor and LPV linearization; model inversion |
| `fuzzymbc.mmf` | Delaunay-based models with multivariate membership functions (MMF), step-wise node insertion, monotonicity, stability and gain constraints |
| `fuzzymbc.dynamic` | ARX models, fuzzy NARX (SISO/MIMO), hybrid fuzzy convolution models (Wiener-type), fuzzy Hammerstein models; steady-state analysis |
| `fuzzymbc.identify` | constrained least squares with prior knowledge (stability, gain, settling time, steady state, sign pattern, monotonicity), recursive estimation with projection, OLS structure selection, model order, evolving TS (eTS/eTS+), gradient-trained TSK (MBGD-RDA) |
| `fuzzymbc.control` | inverse-model (IMC) control, predictor–corrector, predictive functional control, fuzzy GPC with local linearization (16 configurations), full nonlinear MPC (Gauss–Newton SQP), linear MPC and DMC, multivariable MPC, fuzzy Hammerstein MPC, adaptive MPC with prior knowledge, PDC, PI; closed-loop simulation |
| `fuzzymbc.analysis` | rule poles, operating-point analysis, common quadratic Lyapunov functions and PDC gains by LMIs (CVXPY) |
| `fuzzymbc.processes` | pH neutralization reactor, electrical water heater, Skogestad's distillation column (LV), liquid-level tanks, Hammerstein test system; export to python-control |
| `fuzzymbc.datasets`, `plotting` | measured and simulated data of the book, nonlinear benchmarks, plotting helpers |

## Installation

```bash
pip install fuzzymbc            # core
pip install "fuzzymbc[lmi]"     # + CVXPY for LMI stability analysis and PDC design
pip install "git+https://github.com/ComplexSystemsIntelligence/fuzzymbc"   # development version
```

Python ≥ 3.10; depends on numpy, scipy, scikit-learn ≥ 1.6, pandas, matplotlib,
osqp ≥ 1.0, control ≥ 0.10 and fuzzyclust ≥ 1.0.

## Quick start

```python
import numpy as np
from fuzzymbc import FuzzyNARX, TSModel
from fuzzymbc.control import FuzzyMPC, simulate_closed_loop
from fuzzymbc.processes import HammersteinSystem

plant = HammersteinSystem()
u = np.repeat(np.random.default_rng(0).uniform(1, 2, 60), 10)
y = plant.simulate(u)[:, 0]

model = FuzzyNARX(TSModel(n_sets=5), na=1, nb=1).fit(u, y)   # fuzzy NARX model
mpc = FuzzyMPC(model, hp2=10, hc=2, lam=0.1, u_min=1, u_max=2,
               linearization="taylor", strategy="linearized")  # or strategy="nmpc"
r = np.repeat([5.0, 6.0, 4.6, 7.0], 100)
result = simulate_closed_loop(plant, mpc, r, u0=[1.5])
print(result.ise)
```

## Examples and book

`examples/` holds one runnable script per example of the book (sphinx-gallery
format, 14 sections, 32 scripts). `book/build_figures.py` runs them and stores
every figure and every number quoted in the book; `book/main.tex` is the book
(LaTeX, `latexmk -pdf main.tex`). Two data sets are measurements (Box–Jenkins gas
furnace, liquid-level laboratory rig); all other results come from simulated
first-principles models, and every figure made from simulated data is marked so.


## Citing

J. Abonyi, *fuzzymbc: fuzzy model based control in Python, with the open textbook Fuzzy Model Identification for Control (second edition)*, Zenodo, 2026. [doi:10.5281/zenodo.25443438](https://doi.org/10.5281/zenodo.25443438)

```bibtex
@software{abonyi_fuzzymbc,
  author    = {Abonyi, J{\'a}nos},
  title     = {fuzzymbc: fuzzy model based control in Python, with the open textbook Fuzzy Model Identification for Control (second edition)},
  publisher = {Zenodo},
  year      = {2026},
  doi       = {10.5281/zenodo.25443438},
  url       = {https://doi.org/10.5281/zenodo.25443438}
}
```

## License

Code: MIT. Book text and figures: CC BY 4.0.
