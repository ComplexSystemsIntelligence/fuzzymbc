Migrating from the MATLAB programs
==================================

The MATLAB programs of the first edition were scripts and Simulink diagrams,
one folder per example. The book appendix *From the MATLAB programs to
fuzzymbc* maps every folder to a gallery script and every function to its
Python counterpart. The main correspondences:

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - MATLAB
     - fuzzymbc
   * - ``ftrapezoid``, ``Ruspini``, ``gridinit``
     - :class:`~fuzzymbc.membership.Partition`, :class:`~fuzzymbc.membership.RuleAntecedent`
   * - ``fuzid``, ``zofuzid``, ``locglobid``
     - :class:`~fuzzymbc.TSModel` (``estimation="local" | "global" | "combined"``)
   * - ``gener``, ``constrid``
     - :func:`~fuzzymbc.arx_constraints`, :class:`~fuzzymbc.LinearConstraints`
   * - ``polytloc``, ``polytglob``, ``gFH``
     - :class:`~fuzzymbc.FuzzyHammerstein`
   * - ``MMFdemo``, ``mmfboxj``, ``mmfph``
     - :class:`~fuzzymbc.MMFModel`
   * - ``shfcm``, ``irgen``
     - :class:`~fuzzymbc.HFCM`, :class:`~fuzzymbc.GammaIRM`
   * - ``lindmc``, ``lingpcS``, ``gdcont``
     - :class:`~fuzzymbc.control.DMC`, :class:`~fuzzymbc.control.LinearMPC`, :class:`~fuzzymbc.control.FuzzyMPC`
   * - ``pHsolve``, ``cola_lv``
     - :class:`~fuzzymbc.processes.PHProcess`, :class:`~fuzzymbc.processes.DistillationColumn`

Regressors follow the ``fuzzyclust`` convention
``[y(k-1), ..., y(k-na), u(k-nk), ...]``; quadratic programs are solved by
OSQP instead of ``quadprog``.
