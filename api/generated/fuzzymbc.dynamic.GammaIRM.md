> Second-order (two equal time constants) IRM h_jpropto p^2 t_j e^-p t_j. p is a number or a callable of the scheduling vector (the book’s water heater uses p=p_a(F/F_0)^p_b).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.GammaIRM.html

# fuzzymbc.dynamic.GammaIRM

classfuzzymbc.dynamic.GammaIRM(*p=0.1*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#GammaIRM)

Bases: `ImpulseResponse`

Second-order (two equal time constants) IRM $h_j\propto p^2 t_j e^{-p t_j}$.

`p` is a number or a callable of the scheduling vector (the book’s water heater uses $p=p_a(F/F_0)^{p_b}$).
