> Every example of the 2003 book Fuzzy Model Identification for Control is reproduced here with fuzzymbc (Examples 2.1–5.9), together with new examples on clustering-based antecedents, evolving and gradient-trained models…

Source: https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/index.html

# Gallery of examples

Every example of the 2003 book *Fuzzy Model Identification for Control* is reproduced here with `fuzzymbc` (Examples 2.1–5.9), together with new examples on clustering-based antecedents, evolving and gradient-trained models, nonlinear MPC and PDC design. Figures built from simulated data are labeled “simulated data”; the liquid-level rig and the Box–Jenkins furnace are measured data.

## Fuzzy sets, rules and inference

The building blocks of every fuzzy model: membership functions, linguistic variables, Mamdani and Takagi–Sugeno inference, the interpolation of local models, linearization and inversion, and the Python representation of a fuzzy model in `fuzzymbc.fuzzy`.

!

[Membership functions and linguistic variables](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_01_membership_functions.html)

Membership functions and linguistic variables

!

[Mamdani inference step by step: adjusting a shower](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_02_mamdani_shower.html)

Mamdani inference step by step: adjusting a shower

!

[Takagi–Sugeno inference: interpolation of local models](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_03_takagi_sugeno.html)

Takagi–Sugeno inference: interpolation of local models

!

[Local and global interpretation of Takagi–Sugeno models](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_04_local_global.html)

Local and global interpretation of Takagi–Sugeno models

!

[Inversion of a fuzzy model](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_05_inversion.html)

Inversion of a fuzzy model

!

[One representation for every fuzzy model](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_06_python_representation.html)

One representation for every fuzzy model

!

[Writing a Takagi–Sugeno model by hand](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_07_build_by_hand.html)

Writing a Takagi–Sugeno model by hand

!

[Accuracy and interpretability: how many rules?](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_08_accuracy_interpretability.html)

Accuracy and interpretability: how many rules?

## Fuzzy model structures

!

[Crisp and fuzzy rules of a SISO Takagi–Sugeno model (book Example 2.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/01_structures/plot_01_siso_ts.html)

Crisp and fuzzy rules of a SISO Takagi–Sugeno model (book Example 2.1)

!

[Ruspini partition of a two-dimensional input space (book Example 2.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/01_structures/plot_02_ruspini_grid.html)

Ruspini partition of a two-dimensional input space (book Example 2.2)

!

[A two-dimensional (multivariate) membership function (book Example 2.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/01_structures/plot_03_mmf_membership.html)

A two-dimensional (multivariate) membership function (book Example 2.3)

!

[Derivatives of grid-type fuzzy models (book Example 2.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/01_structures/plot_04_derivatives.html)

Derivatives of grid-type fuzzy models (book Example 2.4)

## Fuzzy models of dynamical systems

!

[Zero-order TS model of a pH process (book Example 3.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_01_ph_zero_order.html)

Zero-order TS model of a pH process (book Example 3.1)

!

[Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_02_hammerstein_local_global.html)

Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2)

!

[Hybrid fuzzy convolution model of the pH process (book Example 3.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_03_ph_hfcm.html)

Hybrid fuzzy convolution model of the pH process (book Example 3.3)

!

[One-step-ahead prediction and free-run simulation](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_04_one_step_vs_simulation.html)

One-step-ahead prediction and free-run simulation

!

[Operating points, local linear models, poles and gains](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_05_operating_point.html)

Operating points, local linear models, poles and gains

!

[Hammerstein and Wiener systems: where the nonlinearity sits](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_06_block_oriented.html)

Hammerstein and Wiener systems: where the nonlinearity sits

!

[Impulse response, step response, gain and FIR models](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_07_impulse_step.html)

Impulse response, step response, gain and FIR models

!

[From an ARX model to state-space form](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_08_state_space.html)

From an ARX model to state-space form

!

[A two-input two-output ARX model: matrices, interactions and directions](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_09_mimo_arx.html)

A two-input two-output ARX model: matrices, interactions and directions

## Consequent identification with prior knowledge

!

[Global and local least squares for a fuzzy model, by hand and with the package](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_00_global_local_ls.html)

Global and local least squares for a fuzzy model, by hand and with the package

!

[Least-squares estimation of a linear ARX model (book Example 4.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_01_arx_least_squares.html)

Least-squares estimation of a linear ARX model (book Example 4.1)

!

[Identification of a Hammerstein system with prior knowledge (book Example 4.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_02_hammerstein_prior.html)

Identification of a Hammerstein system with prior knowledge (book Example 4.2)

!

[Stability of a second-order local model as linear constraints (book Example 4.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_03_stability_region.html)

Stability of a second-order local model as linear constraints (book Example 4.4)

!

[Grey-box identification of a liquid level process from measured data (book Examples 4.5–4.6)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_04_liquid_level_rig.html)

Grey-box identification of a liquid level process from measured data (book Examples 4.5–4.6)

!

[Monotonicity constraints on a grid-type model: Box–Jenkins furnace (book Example 4.8)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_05_box_jenkins_monotone.html)

Monotonicity constraints on a grid-type model: Box–Jenkins furnace (book Example 4.8)

!

[Recursive least squares and forgetting](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_06_recursive_ls.html)

Recursive least squares and forgetting

## Antecedents and model structure

!

[Antecedents from product-space fuzzy clustering (book Section 4.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_01_clustering_antecedents.html)

Antecedents from product-space fuzzy clustering (book Section 4.4)

!

[Model order selection by false nearest neighbors (Feil, Abonyi & Szeifert 2004)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_02_model_order.html)

Model order selection by false nearest neighbors (Feil, Abonyi & Szeifert 2004)

!

[Regressor and rule selection by orthogonal least squares (book Section 4.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_03_ols_structure.html)

Regressor and rule selection by orthogonal least squares (book Section 4.3)

!

[Keeping the linguistic meaning of tuned membership functions (book Example 4.7)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_04_linguistic_interpretability.html)

Keeping the linguistic meaning of tuned membership functions (book Example 4.7)

!

[From fuzzy clusters to fuzzy rules](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_05_clusters_to_rules.html)

From fuzzy clusters to fuzzy rules

!

[How many rules? Cluster validity and model error](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/04_antecedents_structure/plot_06_number_of_rules.html)

How many rules? Cluster validity and model error

## Models with multivariate membership functions

!

[Multivariate membership functions: barycentric coordinates by hand](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/05_mmf/plot_00_barycentric.html)

Multivariate membership functions: barycentric coordinates by hand

!

[Step-wise construction of an MMF model: Box–Jenkins furnace (book Example 4.9)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/05_mmf/plot_01_box_jenkins_mmf.html)

Step-wise construction of an MMF model: Box–Jenkins furnace (book Example 4.9)

!

[MMF model of the pH process with prior knowledge (book Example 4.10)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/05_mmf/plot_02_ph_mmf_prior.html)

MMF model of the pH process with prior knowledge (book Example 4.10)

## Block-oriented fuzzy models

!

[HFCM of an electrical water heater (book Example 4.11)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/06_block_oriented/plot_01_water_heater_hfcm.html)

HFCM of an electrical water heater (book Example 4.11)

!

[Fuzzy Hammerstein model of the water heater (book Examples 4.12–4.13)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/06_block_oriented/plot_02_water_heater_fh.html)

Fuzzy Hammerstein model of the water heater (book Examples 4.12–4.13)

## MIMO identification

!

[MIMO TS model of a high-purity distillation column (book Example 4.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/07_mimo/plot_01_distillation_identification.html)

MIMO TS model of a high-purity distillation column (book Example 4.3)

## Evolving and gradient-trained TS models

!

[Evolving TS model on a drifting process (Angelov & Filev 2004)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/08_online_learning/plot_01_evolving_ts.html)

Evolving TS model on a drifting process (Angelov & Filev 2004)

!

[Gradient-trained TSK models: MBGD-RDA (Wu et al. 2020)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/08_online_learning/plot_02_gradient_tsk.html)

Gradient-trained TSK models: MBGD-RDA (Wu et al. 2020)

## Inverse model based control

!

[A fuzzy PI controller in the loop](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_00_fuzzy_pi_control.html)

A fuzzy PI controller in the loop

!

[Inverse MMF-model based IMC of the pH process (book Example 5.1)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_01_ph_mmf_imc.html)

Inverse MMF-model based IMC of the pH process (book Example 5.1)

!

[Inverse fuzzy model based control of a liquid level process (book Example 5.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_02_liquid_level_inverse.html)

Inverse fuzzy model based control of a liquid level process (book Example 5.2)

!

[A fuzzy PI-type controller](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/09_inverse_control/plot_03_fuzzy_pi_surface.html)

A fuzzy PI-type controller

## Fuzzy model predictive control

!

[The receding-horizon principle and the tuning parameters of MPC](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_00_receding_horizon.html)

The receding-horizon principle and the tuning parameters of MPC

!

[Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_01_sixteen_configurations.html)

Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3)

!

[Fuzzy model based predictive control of the pH process (book Example 5.4)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_02_ph_mpc.html)

Fuzzy model based predictive control of the pH process (book Example 5.4)

!

[The GPC predictor from the Diophantine equation](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_03_gpc_diophantine.html)

The GPC predictor from the Diophantine equation

## Multivariable predictive control

!

[Multivariable fuzzy MPC of a distillation column (book Example 5.5)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/11_multivariable_mpc/plot_01_distillation_mpc.html)

Multivariable fuzzy MPC of a distillation column (book Example 5.5)

## Control with block-oriented models

!

[Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_01_water_heater_pcc_gpc.html)

Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7)

!

[Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/12_block_oriented_control/plot_02_water_heater_fh_mpc.html)

Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8)

## Adaptive grey-box control

!

[Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/13_adaptive_control/plot_01_adaptive_grey_box_mpc.html)

Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9)

## Stability analysis and PDC design

!

[Stable rules, unstable fuzzy model](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/14_stability_pdc/plot_00_stable_rules_unstable_model.html)

Stable rules, unstable fuzzy model

!

[Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/14_stability_pdc/plot_01_pdc_design.html)

Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
