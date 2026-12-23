fuzzymbc: fuzzy model based control in Python
==============================================

.. image:: _static/banner.png
   :alt: fuzzymbc
   :class: fc-banner

**fuzzymbc** identifies fuzzy models of nonlinear dynamical systems from data
and process knowledge and uses them for control. It is the Python successor
of the MATLAB programs of *Fuzzy Model Identification for Control*
(Birkhäuser, 2003), builds on :mod:`fuzzyclust` for clustering-based
identification and on OSQP, python-control and CVXPY for optimization and
analysis.

.. grid:: 1 2 2 3
   :gutter: 3

   .. grid-item-card:: Fuzzy models
      :link: api/ts
      :link-type: doc

      Takagi--Sugeno models on grids or clusters, Delaunay-based MMF models,
      local, global and combined consequent estimation.

   .. grid-item-card:: Dynamic models
      :link: api/dynamic
      :link-type: doc

      Fuzzy NARX, hybrid fuzzy convolution (Wiener-type) and fuzzy
      Hammerstein models, MIMO models, steady-state analysis.

   .. grid-item-card:: Prior knowledge
      :link: api/identify
      :link-type: doc

      Stability, gain, settling-time, steady-state, sign and monotonicity
      constraints solved as quadratic programs; recursive estimation.

   .. grid-item-card:: Structure and online learning
      :link: api/identify
      :link-type: doc

      OLS regressor selection, model order, evolving TS (eTS/eTS+),
      gradient-trained TSK (MBGD-RDA).

   .. grid-item-card:: Model-based control
      :link: api/control
      :link-type: doc

      Inverse-model control, PCC, fuzzy GPC with LPV or Taylor
      linearization, nonlinear MPC, multivariable MPC, FH-MPC, adaptive MPC.

   .. grid-item-card:: Stability and PDC
      :link: api/analysis
      :link-type: doc

      Rule poles, common quadratic Lyapunov functions and parallel
      distributed compensation designed by LMIs.

Quick start
-----------

.. image:: https://zenodo.org/badge/DOI/10.5281/zenodo.25443438.svg
   :target: https://doi.org/10.5281/zenodo.25443438
   :alt: DOI 10.5281/zenodo.25443438

.. image:: https://img.shields.io/pypi/v/fuzzymbc.svg
   :target: https://pypi.org/project/fuzzymbc/
   :alt: PyPI

.. code-block:: bash

   pip install fuzzymbc
   # with CVXPY for PDC design: pip install "fuzzymbc[lmi]"

.. code-block:: python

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

Where to go next
----------------

* :doc:`installation`: requirements and optional extras.
* :doc:`auto_examples/index`: the **example gallery**: every example of the
  first edition and the new methods, one runnable script each.
* :doc:`book`: the **book** *Fuzzy Model Identification for Control* (second edition): online, PDF and EPUB.
* :doc:`api/index`: the API reference.
* :doc:`migration`: coming from the MATLAB programs.

.. toctree::
   :hidden:
   :maxdepth: 2

   installation
   auto_examples/index
   book
   api/index
   choosing
   migration
   citing
   changelog
