Installation
============

``fuzzymbc`` requires Python 3.10 or newer and depends on NumPy, SciPy,
scikit-learn (≥ 1.6), pandas, matplotlib, OSQP (≥ 1.0), python-control (≥ 0.10)
and fuzzyclust (≥ 1.0).

.. code-block:: bash

   pip install "git+https://github.com/ComplexSystemsIntelligence/fuzzymbc"

The package is distributed from GitHub; it is not on PyPI.

Optional extras
---------------

.. code-block:: bash

   pip install "fuzzymbc[lmi] @ git+https://github.com/ComplexSystemsIntelligence/fuzzymbc"    # CVXPY for LMI-based stability analysis and PDC design
   pip install "fuzzymbc[test] @ git+https://github.com/ComplexSystemsIntelligence/fuzzymbc"   # pytest and friends
   pip install "fuzzymbc[docs] @ git+https://github.com/ComplexSystemsIntelligence/fuzzymbc"   # build this documentation
   pip install "fuzzymbc[dev] @ git+https://github.com/ComplexSystemsIntelligence/fuzzymbc"    # everything, plus ruff and build

From source
-----------

.. code-block:: bash

   git clone https://github.com/ComplexSystemsIntelligence/fuzzymbc.git
   cd fuzzymbc
   pip install -e ".[dev]"
   pytest                      # tests, doctests and the MATLAB regression checks

Building the documentation and the book
---------------------------------------

.. code-block:: bash

   # documentation (executes every gallery example)
   sphinx-build -b html docs docs/_build/html

   # book (needs TeX Live with latexmk, biber and the raleway, plex and
   # libertinus font packages)
   book/build.sh
