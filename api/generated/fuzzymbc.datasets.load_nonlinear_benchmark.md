> Benchmarks of nonlinearbenchmark.org through the nonlinear-benchmarks package (optional). name is a function of that package, e.g. "Cascaded_Tanks", "Silverbox", "WienerHammerBenchMark", "EMPS".

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_nonlinear_benchmark.html

# fuzzymbc.datasets.load_nonlinear_benchmark

fuzzymbc.datasets.load_nonlinear_benchmark(*name='Cascaded_Tanks'*, ***kwargs*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/datasets.html#load_nonlinear_benchmark)

Benchmarks of nonlinearbenchmark.org through the `nonlinear-benchmarks` package (optional).

`name` is a function of that package, e.g. `"Cascaded_Tanks"`, `"Silverbox"`, `"WienerHammerBenchMark"`, `"EMPS"`. Returns the `(train,test)` objects of the package (with `u`, `y`, `sampling_time`). Requires `pipinstallnonlinear-benchmarks` and internet access on first use.
