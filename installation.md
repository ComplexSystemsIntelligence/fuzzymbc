> fuzzymbc requires Python 3.10 or newer and depends on NumPy, SciPy, scikit-learn (≥ 1.6), pandas, matplotlib, OSQP (≥ 1.0), python-control (≥ 0.10) and fuzzyclust (≥ 1.0).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/installation.html

# Installation

`fuzzymbc` requires Python 3.10 or newer and depends on NumPy, SciPy, scikit-learn (≥ 1.6), pandas, matplotlib, OSQP (≥ 1.0), python-control (≥ 0.10) and fuzzyclust (≥ 1.0).

```bash
pip install fuzzymbc

```

The package is on PyPI ([https://pypi.org/project/fuzzymbc/](https://pypi.org/project/fuzzymbc/)). The development version is installed from GitHub with `pipinstall"git+https://github.com/ComplexSystemsIntelligence/fuzzymbc"`.

## Optional extras

```bash
pip install "fuzzymbc[lmi]"    # CVXPY for LMI-based stability analysis and PDC design
pip install "fuzzymbc[test]"   # pytest and friends
pip install "fuzzymbc[docs]"   # build this documentation
pip install "fuzzymbc[dev]"    # everything, plus ruff and build

```

## From source

```bash
git clone https://github.com/ComplexSystemsIntelligence/fuzzymbc.git
cd fuzzymbc
pip install -e ".[dev]"
pytest                      # tests, doctests and the MATLAB regression checks

```

## Building the documentation and the book

```bash
# documentation (executes every gallery example)
sphinx-build -b html docs docs/_build/html

# book (needs TeX Live with latexmk, biber and the raleway, plex and
# libertinus font packages)
book/build.sh

```
