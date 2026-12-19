# Changelog

## 1.1.0 (2026-12-19)

- New unified fuzzy core `fuzzymbc.fuzzy`: membership function classes with
  named parameters, `LinguisticVariable`, `Rule`/`RuleBase` with `Term`,
  `Constant` and `Affine` consequents, `Inference` options and `FuzzySystem`
  (Mamdani and Takagi-Sugeno inference, Taylor/LPV linearization, inversion);
  `TSModel.to_system()` / `TSModel.from_system()`.
- `DynamicModel` interface (`predict`, `simulate`, `forecast`, `local_model`,
  `steady_state`) implemented by all dynamic models; predictive controllers use
  `model.local_model`.
- `FuzzyMPC(record=True)` stores predictions and plans for analysis.
- New examples: fuzzy systems (00_fuzzy_systems), one-step vs. simulation,
  operating points, block-oriented structures, receding horizon and tuning.
- Book completely rewritten as a textbook: new introduction, notation list,
  chapters on fuzzy systems, Python representation, dynamic models and dynamic
  fuzzy models, detailed MPC chapter, didactic figures, questions; new cover.

## 1.0.0 (2026-12-19)

First release: the Python successor of the MATLAB programs of *Fuzzy Model
Identification for Control* (Birkhäuser, 2003).

- Takagi–Sugeno and Delaunay-based (MMF) models with local, global and combined
  estimation, linearization and inversion; clustering antecedents via fuzzyclust.
- Fuzzy NARX, hybrid fuzzy convolution and fuzzy Hammerstein models, MIMO models.
- Identification with prior knowledge as quadratic programs (OSQP); recursive
  estimation with projection; OLS structure selection; eTS/eTS+; MBGD-RDA TSK.
- Controllers: inverse-model control, predictor–corrector, PCC, fuzzy GPC with
  LPV or Taylor linearization, nonlinear MPC, linear MPC, DMC, multivariable MPC,
  FH-MPC, adaptive MPC, PDC (LMI design), PI.
- Process simulators of the book; measured and simulated data sets.
- 32 gallery examples reproducing and extending every example of the book;
  MATLAB regression tests.
