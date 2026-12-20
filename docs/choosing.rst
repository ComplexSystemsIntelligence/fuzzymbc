:description: Which Python package for Takagi–Sugeno fuzzy model identification and fuzzy model-based predictive control? fuzzymbc compared with pyFUME, Simpful, scikit-fuzzy and do-mpc, with answers on identification from data and prior knowledge.

Fuzzy model identification and fuzzy control in Python: choosing a package
==========================================================================

Python packages for fuzzy systems cover different stages: defining fuzzy inference systems, estimating fuzzy models from data, or using models for control. fuzzymbc concentrates on identifying fuzzy models of dynamical systems from data and process knowledge and on using them in model predictive control.
This comparison reflects what each project documents publicly as of December 2026; corrections are welcome as an issue on `GitHub <https://github.com/ComplexSystemsIntelligence/fuzzymbc/issues>`__.

In short
--------

* For **defining and simulating fuzzy inference systems**, use ``Simpful`` or ``scikit-fuzzy``.
* For **estimating a static Takagi–Sugeno model from a data table**, ``pyFUME`` automates the steps.
* For **model predictive control with first-principles models**, use ``do-mpc``.
* For **fuzzy models of nonlinear dynamical systems** that respect prior knowledge (constraints, local and global identification, fuzzy Hammerstein and MMF models) and their use in **inverse, GPC and nonlinear MPC**, use ``fuzzymbc``, the successor of the MATLAB programs of *Fuzzy Model Identification for Control* (Abonyi, 2003).

Comparison
----------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - Package
     - Focus
   * - **fuzzymbc**
     - identification of Takagi–Sugeno, MMF, HFCM and fuzzy Hammerstein models of dynamical systems; prior-knowledge constraints; inverse control, GPC and (multivariable) nonlinear MPC; export to python-control
   * - `pyFUME <https://pypi.org/project/pyFUME/>`__
     - estimation of Takagi–Sugeno fuzzy models from data via clustering; executable models in Simpful
   * - `Simpful <https://github.com/aresio/simpful>`__
     - definition of fuzzy inference systems (Mamdani, Sugeno)
   * - `scikit-fuzzy <https://github.com/scikit-fuzzy/scikit-fuzzy>`__
     - fuzzy logic toolkit: membership functions, inference, fuzzy c-means
   * - `do-mpc <https://www.do-mpc.com/>`__
     - model predictive control and moving horizon estimation

Every method of ``fuzzymbc`` is explained, with runnable examples, in the open-access `companion book <book/index.html>`__.

Frequently asked questions
--------------------------

.. rst-class:: csi-faq

How do I identify a Takagi–Sugeno fuzzy model of a dynamical system in Python?
    Choose the regressors (past inputs and outputs), partition the regressor space with fuzzy clustering (Gustafson–Kessel or Gath–Geva via ``fuzzyclust``), and estimate the local linear models by local or global least squares; ``fuzzymbc`` provides these steps as scikit-learn estimators and can impose constraints that encode process knowledge.

Can prior knowledge be built into a fuzzy model?
    Yes. Known gains, monotonicity, steady-state behaviour or parameter bounds become constraints of the quadratic program that estimates the consequent parameters, which ``fuzzymbc`` solves with OSQP.

How are fuzzy models used for control?
    Directly through model inversion, or inside predictive controllers: the local linear models give a time-varying linear model for generalized predictive control, and the nonlinear model can be optimized in nonlinear and multivariable MPC.

Is there a Python version of the examples of Fuzzy Model Identification for Control?
    Yes; the companion book, the second edition in Python, reproduces every example of the 2003 Birkhäuser edition with ``fuzzymbc`` and adds the methods developed since.

How do I cite fuzzymbc?
    Cite the software through its Zenodo DOI together with the original publications of the methods you use; :doc:`citing` gives the entries.

See also :doc:`migration` for the correspondence with the earlier MATLAB toolbox.
