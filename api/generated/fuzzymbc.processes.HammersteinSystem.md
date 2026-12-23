> First-order Hammerstein system of Examples 3.2, 4.2 and 5.3. y(k+1)=a_1y(k)+b_1f(u(k)), f(u)=3u^2-5u+6, a_1=0.9, b_1=0.1 (unit static gain of the linear part).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.HammersteinSystem.html

# fuzzymbc.processes.HammersteinSystem

classfuzzymbc.processes.HammersteinSystem(*x0=None*, *a1=0.9*, *b1=0.1*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/processes/models.html#HammersteinSystem)

Bases: [`DiscreteProcess`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DiscreteProcess.html#fuzzymbc.processes.DiscreteProcess)

First-order Hammerstein system of Examples 3.2, 4.2 and 5.3.

$y(k+1)=a_1y(k)+b_1f(u(k))$, $f(u)=3u^2-5u+6$, $a_1=0.9$, $b_1=0.1$ (unit static gain of the linear part).

## Examples using `fuzzymbc.processes.HammersteinSystem`

!

[Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_02_hammerstein_local_global.html)

Local and global identification of a Hammerstein system (book Examples 3.2 and 4.2)

!

[One-step-ahead prediction and free-run simulation](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/02_dynamic/plot_04_one_step_vs_simulation.html)

One-step-ahead prediction and free-run simulation

!

[Identification of a Hammerstein system with prior knowledge (book Example 4.2)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_02_hammerstein_prior.html)

Identification of a Hammerstein system with prior knowledge (book Example 4.2)

!

[The receding-horizon principle and the tuning parameters of MPC](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_00_receding_horizon.html)

The receding-horizon principle and the tuning parameters of MPC

!

[Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/10_predictive_control/plot_01_sixteen_configurations.html)

Model application versus model identification: 16 fuzzy MPC configurations (book Example 5.3)
