> The MATLAB programs of the first edition were scripts and Simulink diagrams, one folder per example.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/migration.html

# Migrating from the MATLAB programs

The MATLAB programs of the first edition were scripts and Simulink diagrams, one folder per example. The book appendix *From the MATLAB programs to fuzzymbc* maps every folder to a gallery script and every function to its Python counterpart. The main correspondences:

| MATLAB | fuzzymbc |
|---|---|
| `ftrapezoid`, `Ruspini`, `gridinit` | [`Partition`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Partition.html#fuzzymbc.membership.Partition), [`RuleAntecedent`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.RuleAntecedent.html#fuzzymbc.membership.RuleAntecedent) |
| `fuzid`, `zofuzid`, `locglobid` | `TSModel` (`estimation="local"\|"global"\|"combined"`) |
| `gener`, `constrid` | `arx_constraints()`, `LinearConstraints` |
| `polytloc`, `polytglob`, `gFH` | `FuzzyHammerstein` |
| `MMFdemo`, `mmfboxj`, `mmfph` | `MMFModel` |
| `shfcm`, `irgen` | `HFCM`, `GammaIRM` |
| `lindmc`, `lingpcS`, `gdcont` | [`DMC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.DMC.html#fuzzymbc.control.DMC), [`LinearMPC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.LinearMPC.html#fuzzymbc.control.LinearMPC), [`FuzzyMPC`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.FuzzyMPC.html#fuzzymbc.control.FuzzyMPC) |
| `pHsolve`, `cola_lv` | [`PHProcess`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.PHProcess.html#fuzzymbc.processes.PHProcess), [`DistillationColumn`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.processes.DistillationColumn.html#fuzzymbc.processes.DistillationColumn) |

Regressors follow the `fuzzyclust` convention `[y(k-1),...,y(k-na),u(k-nk),...]`; quadratic programs are solved by OSQP instead of `quadprog`.
