> Data sets of the 2003 book and loaders of external benchmarks. Every loader returns a Dataset whose measured flag states whether the data come from a real process (True) or from a simulation (False);

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/datasets.html

# `fuzzymbc.datasets`

Data sets of the 2003 book and loaders of external benchmarks.

Every loader returns a [`Dataset`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.Dataset.html#fuzzymbc.datasets.Dataset) whose `measured` flag states whether the data come from a real process (`True`) or from a simulation (`False`); figures and the book label simulated data accordingly.

Measured and simulated data of the book examples, nonlinear benchmarks.

## Classes

| [`Dataset`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.Dataset.html#fuzzymbc.datasets.Dataset)(data, description, measured, source) | A data set with provenance. |
|---|---|

## Functions

| [`load_box_jenkins`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_box_jenkins.html#fuzzymbc.datasets.load_box_jenkins)() | Box–Jenkins gas furnace (296 samples, 9 s): input gas flow rate, output CO2 concentration (%). |
|---|---|
| [`load_ph_identification`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_identification.html#fuzzymbc.datasets.load_ph_identification)() | Identification data of the pH process (2500 samples, 0.2 min), book Examples 3.1 and 4.10. |
| [`load_ph_titration`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_ph_titration.html#fuzzymbc.datasets.load_ph_titration)() | Steady-state titration curve of the pH process (101 points), simulated. |
| [`load_liquid_level_rig`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_liquid_level_rig.html#fuzzymbc.datasets.load_liquid_level_rig)() | Liquid level laboratory rig, book Examples 4.4–4.6 (1400 samples, 2.5 s) — **measured**. |
| [`load_distillation_identification`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_distillation_identification.html#fuzzymbc.datasets.load_distillation_identification)() | Closed-loop identification data of the distillation column (10 000 samples, 2 min), Example 4.3. |
| [`load_water_heater_steady_states`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_steady_states.html#fuzzymbc.datasets.load_water_heater_steady_states)() | Steady-state outlet temperatures of the water heater for 7 heating signals x 5 flow rates (simulated). |
| [`load_water_heater_fh`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_water_heater_fh.html#fuzzymbc.datasets.load_water_heater_fh)() | Identification data of the fuzzy Hammerstein water-heater model (501 samples, 2 s), Example 4.13 (simulated). |
| [`load_nonlinear_benchmark`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_nonlinear_benchmark.html#fuzzymbc.datasets.load_nonlinear_benchmark)([name]) | Benchmarks of nonlinearbenchmark.org through the `nonlinear-benchmarks` package (optional). |
