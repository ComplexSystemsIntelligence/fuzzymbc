# B From the MATLAB programs to fuzzymbc

> The programs of the first edition were MATLAB scripts and Simulink diagrams, one folder per example.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/b-from-the-matlab-programs-to.html

## Appendix B
From the MATLAB programs to fuzzymbc

The programs of the first edition were MATLAB scripts and Simulink diagrams, one folder per example. Table [B.1] maps each folder to the script of the example gallery that reproduces it, table [B.2] maps the reusable functions to the classes and functions of fuzzymbc. The MATLAB sources themselves are kept, unmodified, at [https://www.abonyilab.com/books/fmbook](https://www.abonyilab.com/books/fmbook).

Table B.1. MATLAB example folders and the corresponding gallery scripts of fuzzymbc.

| MATLAB folder | example | fuzzymbc gallery script |
|---|---|---|
| E2_1_TS_Siso | 2.1 | 01_structures/plot_01_siso_ts.py |
| E2_2_Ruspini | 2.2 | 01_structures/plot_02_ruspini_grid.py |
| E2_3_MMF | 2.3–2.4 | 01_structures/plot_03, plot_04 |
| E3_1_ZO_PH | 3.1 | 02_dynamic/plot_01_ph_zero_order.py |
| E3_2_Hamm, E4_2_Hamm(cont) | 3.2, 4.2 | 02_dynamic/plot_02, 03_prior_knowledge/plot_02 |
| E3_3_HFCM_PH | 3.3 | 02_dynamic/plot_03_ph_hfcm.py |
| E4_3_Mimodest, A3_Distill | 4.3 | 07_mimo/plot_01_distillation_identification.py |
| E4_6_PriorLiq | 4.6 | 03_prior_knowledge/plot_04_liquid_level_rig.py |
| E4_8_BoxJenkins | 4.8 | 03_prior_knowledge/plot_05_box_jenkins_monotone.py |
| E4_9_MMF | 4.9 | 05_mmf/plot_01_box_jenkins_mmf.py |
| E4_10_MMF_PH | 4.10 | 05_mmf/plot_02_ph_mmf_prior.py |
| E4_11_HFCM_WH | 4.11 | 06_block_oriented/plot_01_water_heater_hfcm.py |
| E4_13_FH_WH | 4.13 | 06_block_oriented/plot_02_water_heater_fh.py |
| E5_1_MMF_PH | 5.1 | 09_inverse_control/plot_01_ph_mmf_imc.py |
| E5_2_IMC_Liq | 5.2 | 09_inverse_control/plot_02_liquid_level_inverse.py |
| E5_3_MPC_Appl | 5.3–5.9 | 10_…13_ |
|  |

Table B.2. MATLAB functions and their fuzzymbc counterparts.

| MATLAB | fuzzymbc |
|---|---|
| ftrapezoid, Ruspini, gridinit | membership.trapezoid, Partition.ruspini, RuleAntecedent |
| fuzeval, simTS, tssiso | TSModel.predict, FuzzyNARX.simulate |
| fuzid, zofuzid, locglobid | TSModel.fit with estimation="local"\|"global"\|"combined" |
| gener, constrid, unconstrid | arx_constraints, LinearConstraints, estimate_consequents |
| recursive, consproject | identify.recursive_least_squares, project_onto_constraints |
| polytloc, polytglob, polytsmooth | FuzzyHammerstein (method="alternating"\|"projection") |
| gFH, hammstac, stacgen, stationer | FuzzyHammerstein.static, steady_state, steady_state_curve |
| MMFdemo, delunfun, dels, mmfboxj, mmfph | MMFModel, gradient_constraints, stability_gain_constraints |
| invdels1, invdelunfun, finverz | FuzzyModelMixin.invert, InverseModelController |
| shfcm, shfcmwh, irgen, irmfun | HFCM, FirstOrderIRM, GammaIRM, fit_gamma_irm |
| idmfuzdesthl, simmfuzhls | FuzzyNARX with multiple outputs |
| lindmc, lindmcS, lindmcc, lingpcS | DMC, LinearMPC, FuzzyMPC, dynamic_matrix, solve_gpc_qp |
| gdcont, iterative | FuzzyMPC(strategy="nmpc"), FuzzyHammersteinMPC |
| runimc, runinverz, runpid, runobjpid | simulate_closed_loop, PIController, PredictorCorrector |
| pHsolve, cola_lv, colamod | PHProcess, DistillationColumn |
| rajz*, plotres*, stacplot | fuzzymbc.plotting |
|  |

Three conventions differ from the MATLAB code. Regressors follow fuzzyclust: the regression vector of a NARX model is [y(k−1),…,y(k−na),u(k−nk),…], assembled by make_regressors. All estimators follow the scikit-learn interface (fit, predict, get_params), so they can be cloned, cross-validated and placed in pipelines. Quadratic programs are solved by OSQP instead of quadprog; the results agree with the MATLAB coefficients of the first edition to the solver tolerance (the regression test tests/data/matlab_fmodel.npz).
