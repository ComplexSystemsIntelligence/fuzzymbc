> Release history of fuzzymbc: new methods, changes and fixes in every version.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/changelog.html

# Changelog

## 1.2.2 (2026-12-23)

- Recursive least squares no longer winds up. While the regressors stay constant (steady operation), forgetting inflated the covariance matrix exponentially and the estimate drifted far from the true parameters. Above `max_trace` the forgetting is switched off, in `recursive_least_squares`, `AdaptiveFuzzyMPC` and, through the former, in the recursive fit of the Hammerstein model. The default `"auto"` is ten times the initial trace; `None` restores the old behaviour. The covariance matrix is kept symmetric.

- Results that may change: long periods without excitation with a forgetting factor below one. The examples of the gallery and the book are unchanged.

## 1.2.1 (2026-12-20)

Corrections after an independent expert review of version 1.2.0.

- QP safeguards: `QPResult.success` now requires a solved status, a finite solution and constraint satisfaction within tolerance; unbounded problems are detected; `QPResult.checked()` raises `QPError`. Constrained estimation, projection, MMF and Hammerstein fits never return the iterate of a failed solve.

- MPC: an infeasible QP no longer yields the solver iterate (e.g. a move of 2e9); output constraints are relaxed first, and if the input constraints themselves are infeasible the safest admissible move is applied and reported (`"infeasible:safemove"`). NMPC line search accepts steps that reduce the output-constraint violation and checks the final plan. FH-MPC and adaptive MPC keep the last valid solution/model on failure.

- Stability constraints: strict Schur region with a margin for `"exact"`; the legacy `"book"` conditions are documented as a screening step (they admit complex poles and are not sufficient for orders above two).

- PDC: `pdc_certificate` checks the LMI solution in the original variables; `pdc_gains` uses CLARABEL by default and rejects uncertified solutions; rules without data are removed before the design.

- `TSModel.invert` finds touching roots; `MMFModel.jacobian` is zero where the input is clipped; `FuzzyNARX.steady_state` warns and returns NaN when no equilibrium exists. ISE/IAE documented as sample sums.

- Book: corrections of the review (stability conditions, MPC feasibility, PDC certificate and empty rule, seed sensitivity of gradient training, MATLAB agreement figures, constraint-set effects, ISE conventions), new preface opening, one-sentence statement on the use of AI in the imprint, source revision in the imprint, example gallery links all 67 example figures, build fails on missing, duplicate or non-finite results.

## 1.2.0 (2026-12-20)

- Book reorganized and extended (second revision): 15 chapters in three parts. Introduction starts from control tasks, signals, loops and PID control and explains first-principles, data-driven and fuzzy models; fuzzy systems and their Python representation merged; dynamic models and dynamic fuzzy models merged (impulse and step responses, gain, state space, MIMO matrices).

- Identification chapter rebuilt in the order of system identification: problem statement, least squares, the nonlinear problem, global and local least squares for fuzzy models, recursive least squares, then constraints.

- New antecedent chapter: fuzzy c-means, Gustafson–Kessel, Gath–Geva and modified Gath–Geva clustering, clusters as rules, operating regimes, RBF and local model network interpretation, cluster validity.

- Control part: rule-based fuzzy PI controller in the loop, control-loop diagrams for every controller, MPC framework separated from DMC and GPC (CARIMA model, Diophantine predictor), stability example.

- Numbered worked examples with code in every chapter; process drawings; orthogonal block diagrams; further-reading sections folded into the text.

- New `FuzzyPIController`; new example scripts (global/local LS, RLS, clusters to rules, number of rules, barycentric coordinates, fuzzy PI control, GPC Diophantine predictor, stable rules/unstable model).

## 1.1.0 (2026-12-19)

- New unified fuzzy core `fuzzymbc.fuzzy`: membership function classes with named parameters, `LinguisticVariable`, `Rule`/`RuleBase` with `Term`, `Constant` and `Affine` consequents, `Inference` options and `FuzzySystem` (Mamdani and Takagi-Sugeno inference, Taylor/LPV linearization, inversion); `TSModel.to_system()` / `TSModel.from_system()`.

- `DynamicModel` interface (`predict`, `simulate`, `forecast`, `local_model`, `steady_state`) implemented by all dynamic models; predictive controllers use `model.local_model`.

- `FuzzyMPC(record=True)` stores predictions and plans for analysis.

- New examples: fuzzy systems (00_fuzzy_systems), one-step vs. simulation, operating points, block-oriented structures, receding horizon and tuning.

- Book completely rewritten as a textbook: new introduction, notation list, chapters on fuzzy systems, Python representation, dynamic models and dynamic fuzzy models, detailed MPC chapter, didactic figures, questions; new cover.

## 1.0.0 (2026-12-19)

First release: the Python successor of the MATLAB programs of *Fuzzy Model Identification for Control* (Birkhäuser, 2003).

- Takagi–Sugeno and Delaunay-based (MMF) models with local, global and combined estimation, linearization and inversion; clustering antecedents via fuzzyclust.

- Fuzzy NARX, hybrid fuzzy convolution and fuzzy Hammerstein models, MIMO models.

- Identification with prior knowledge as quadratic programs (OSQP); recursive estimation with projection; OLS structure selection; eTS/eTS+; MBGD-RDA TSK.

- Controllers: inverse-model control, predictor–corrector, PCC, fuzzy GPC with LPV or Taylor linearization, nonlinear MPC, linear MPC, DMC, multivariable MPC, FH-MPC, adaptive MPC, PDC (LMI design), PI.

- Process simulators of the book; measured and simulated data sets.

- 32 gallery examples reproducing and extending every example of the book; MATLAB regression tests.
