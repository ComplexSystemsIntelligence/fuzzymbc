# C The example gallery

> Every example of the first edition and every new method of the package has a runnable script.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/c-the-example-gallery.html

## Appendix C
The example gallery

Every example of the first edition and every new method of the package has a runnable script. The scripts load the data distributed with the package or simulate it (and say so on the figure), explain the method in their comments and print the numbers quoted in the text. The same scripts produce the gallery of the online documentation, the Jupyter notebooks, and every computed figure and code listing of this book. The tables below list them by folder of examples/, with the first figure of the book that each script produced.

### C.1 Fuzzy systems and their Python representation

Folder examples/00_fuzzy_systems/. The methods are described in chapter [2](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-420002).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_membership_functions.py | Membership functions and linguistic variables | [2.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-45001r2) |
|  |  |  |
| plot_02_mamdani_shower.py | Mamdani inference step by step: adjusting a shower | [2.8](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-51061r8) |
|  |  |  |
| plot_03_takagi_sugeno.py | Takagi–Sugeno inference: interpolation of local models | — |
|  |  |  |
| plot_04_local_global.py | Local and global interpretation of Takagi–Sugeno models | — |
|  |  |  |
| plot_05_inversion.py | Inversion of a fuzzy model | — |
|  |  |  |
| plot_06_python_representation.py | One representation for every fuzzy model | — |
|  |  |  |
| plot_07_build_by_hand.py | Writing a Takagi–Sugeno model by hand | — |
|  |  |  |
| plot_08_accuracy_interpretability.py | Accuracy and interpretability: how many rules? | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.2 Fuzzy model structures

Folder examples/01_structures/. The methods are described in chapter [2](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-420002).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_siso_ts.py | Crisp and fuzzy rules of a SISO Takagi–Sugeno model (book Example 2.1) | — |
|  |  |  |
| plot_02_ruspini_grid.py | Ruspini partition of a two-dimensional input space (book Example 2.2) | — |
|  |  |  |
| plot_03_mmf_membership.py | A two-dimensional (multivariate) membership function (book Example 2.3) | — |
|  |  |  |
| plot_04_derivatives.py | Derivatives of grid-type fuzzy models (book Example 2.4) | [2.18](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-59001r18) |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.3 Dynamic models and dynamic fuzzy models

Folder examples/02_dynamic/. The methods are described in chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_ph_zero_order.py | Zero-order TS model of a pH process (book Example 3.1) | — |
|  |  |  |
| plot_02_hammerstein_local_global.py | Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2) | — |
|  |  |  |
| plot_03_ph_hfcm.py | Hybrid fuzzy convolution model of the pH process (book Example 3.3) | — |
|  |  |  |
| plot_04_one_step_vs_simulation.py | One-step-ahead prediction and free-run simulation | — |
|  |  |  |
| plot_05_operating_point.py | Operating points, local linear models, poles and gains | — |
|  |  |  |
| plot_06_block_oriented.py | Hammerstein and Wiener systems: where the nonlinearity sits | — |
|  |  |  |
| plot_07_impulse_step.py | Impulse response, step response, gain and FIR models | — |
|  |  |  |
| plot_08_state_space.py | From an ARX model to state-space form | — |
|  |  |  |
| plot_09_mimo_arx.py | A two-input two-output ARX model: matrices, interactions and directions | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.4 Identification with prior knowledge

Folder examples/03_prior_knowledge/. The methods are described in chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_00_global_local_ls.py | Global and local least squares for a fuzzy model, by hand and with the package | — |
|  |  |  |
| plot_01_arx_least_squares.py | Least-squares estimation of a linear ARX model (book Example 4.1) | — |
|  |  |  |
| plot_02_hammerstein_prior.py | Identification of a Hammerstein system with prior knowledge (book Example 4.2) | — |
|  |  |  |
| plot_03_stability_region.py | Stability of a second-order local model as linear constraints (book Example 4.4) | — |
|  |  |  |
| plot_04_liquid_level_rig.py | Grey-box identification of a liquid level process from measured data (book Examples 4.5–4.6) | — |
|  |  |  |
| plot_05_box_jenkins_monotone.py | Monotonicity constraints on a grid-type model: Box–Jenkins furnace (book Example 4.8) | — |
|  |  |  |
| plot_06_recursive_ls.py | Recursive least squares and forgetting | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.5 Antecedent identification and structure selection

Folder examples/04_antecedents_structure/. The methods are described in chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_clustering_antecedents.py | Antecedents from product-space fuzzy clustering (book Section 4.4) | — |
|  |  |  |
| plot_02_model_order.py | Model order selection by false nearest neighbors (Feil, Abonyi & Szeifert 2004) | — |
|  |  |  |
| plot_03_ols_structure.py | Regressor and rule selection by orthogonal least squares (book Section 4.3) | — |
|  |  |  |
| plot_04_linguistic_interpretability.py | Keeping the linguistic meaning of tuned membership functions (book Example 4.7) | — |
|  |  |  |
| plot_05_clusters_to_rules.py | From fuzzy clusters to fuzzy rules | — |
|  |  |  |
| plot_06_number_of_rules.py | How many rules? Cluster validity and model error | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.6 Delaunay-based (MMF) models

Folder examples/05_mmf/. The methods are described in chapter [6](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1500006).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_00_barycentric.py | Multivariate membership functions: barycentric coordinates by hand | — |
|  |  |  |
| plot_01_box_jenkins_mmf.py | Step-wise construction of an MMF model: Box–Jenkins furnace (book Example 4.9) | — |
|  |  |  |
| plot_02_ph_mmf_prior.py | MMF model of the pH process with prior knowledge (book Example 4.10) | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.7 Block-oriented fuzzy models

Folder examples/06_block_oriented/. The methods are described in chapter [7](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1610007).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_water_heater_hfcm.py | HFCM of an electrical water heater (book Example 4.11) | — |
|  |  |  |
| plot_02_water_heater_fh.py | Fuzzy Hammerstein model of the water heater (book Examples 4.12–4.13) | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.8 Multivariable fuzzy models

Folder examples/07_mimo/. The methods are described in chapter [8](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-1740008).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_distillation_identification.py | MIMO TS model of a high-purity distillation column (book Example 4.3) | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.9 Evolving and gradient-trained models

Folder examples/08_online_learning/. The methods are described in chapter [9](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1860009).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_evolving_ts.py | Evolving TS model on a drifting process (Angelov & Filev 2004) | — |
|  |  |  |
| plot_02_gradient_tsk.py | Gradient-trained TSK models: MBGD-RDA (Wu et al. 2020) | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.10 Inverse-model and internal-model control

Folder examples/09_inverse_control/. The methods are described in chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_00_fuzzy_pi_control.py | A fuzzy PI controller in the loop | — |
|  |  |  |
| plot_01_ph_mmf_imc.py | Inverse MMF-model based IMC of the pH process (book Example 5.1) | — |
|  |  |  |
| plot_02_liquid_level_inverse.py | Inverse fuzzy model based control of a liquid level process (book Example 5.2) | — |
|  |  |  |
| plot_03_fuzzy_pi_surface.py | A fuzzy PI-type controller | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.11 Fuzzy model predictive control

Folder examples/10_predictive_control/. The methods are described in chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_00_receding_horizon.py | The receding-horizon principle and the tuning parameters of MPC | [11.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-214002r2) |
|  |  |  |
| plot_01_sixteen_configurations.py | Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3) | — |
|  |  |  |
| plot_02_ph_mpc.py | Fuzzy model based predictive control of the pH process (book Example 5.4) | — |
|  |  |  |
| plot_03_gpc_diophantine.py | The GPC predictor from the Diophantine equation | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.12 Multivariable predictive control

Folder examples/11_multivariable_mpc/. The methods are described in chapter [12](https://complexsystemsintelligence.github.io/fuzzymbc/book/12-multivariable-fuzzy-predictive-control.html#x18-23300012).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_distillation_mpc.py | Multivariable fuzzy MPC of a distillation column (book Example 5.5) | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.13 Control with block-oriented models

Folder examples/12_block_oriented_control/. The methods are described in chapter [13](https://complexsystemsintelligence.github.io/fuzzymbc/book/13-control-with-block-oriented-fuzzy.html#x19-24100013).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_water_heater_pcc_gpc.py | Predictor–corrector and GPC control with the HFCM: water heater (book Examples 5.6–5.7) | — |
|  |  |  |
| plot_02_water_heater_fh_mpc.py | Fuzzy Hammerstein model based predictive control of the water heater (book Example 5.8) | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.14 Adaptive control with prior knowledge

Folder examples/13_adaptive_control/. The methods are described in chapter [14](https://complexsystemsintelligence.github.io/fuzzymbc/book/14-adaptive-grey-box-predictive-control.html#x20-25200014).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_01_adaptive_grey_box_mpc.py | Adaptive grey-box fuzzy MPC of a liquid level process (book Example 5.9) | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |

### C.15 Stability and parallel distributed compensation

Folder examples/14_stability_pdc/. The methods are described in chapter [15](https://complexsystemsintelligence.github.io/fuzzymbc/book/15-stability-analysis-and-parallel-distributed.html#x21-26000015).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |
|  |  |  |
| plot_00_stable_rules_unstable_model.py | Stable rules, unstable fuzzy model | — |
|  |  |  |
| plot_01_pdc_design.py | Lyapunov stability and PDC design for a fuzzy NARX model (Tanaka & Wang 2001) | — |
|  |  |  |
|  |
|  |
|  |
|  |
|  |
|  |
