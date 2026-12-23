> First-order (CSTR) residence-time distribution h_jpropto e^-jΔ t/τ(mathbf d). tau is a number or a callable of the scheduling vector, e.g. the residence time V/F of a stirred tank.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.dynamic.FirstOrderIRM.html

# fuzzymbc.dynamic.FirstOrderIRM

classfuzzymbc.dynamic.FirstOrderIRM(*tau=1.0*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/dynamic/hfcm.html#FirstOrderIRM)

Bases: `ImpulseResponse`

First-order (CSTR) residence-time distribution $h_j\propto e^{-j\Delta t/\tau(\mathbf d)}$.

`tau` is a number or a callable of the scheduling vector, e.g. the residence time $V/F$ of a stirred tank.
