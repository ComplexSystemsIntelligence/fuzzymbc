> Closed-loop simulation result with standard performance indices. Sum of absolute errors over the samples, per output (multiply by the sampling time for the integral).

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.ClosedLoopResult.html

# fuzzymbc.control.ClosedLoopResult

classfuzzymbc.control.ClosedLoopResult(*t*, *y*, *u*, *r*, *d=None*, *info=<factory>*, *label=''*)[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/control/base.html#ClosedLoopResult)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Closed-loop simulation result with standard performance indices.

propertyiae

Sum of absolute errors over the samples, per output (multiply by the sampling time for the integral).

propertyise

Sum of squared errors over the samples, per output.

A sample sum, in (output unit)^2; multiply by the sampling time for the integral in (output unit)^2 x (time unit).

propertytotal_variation

Sum of absolute input moves (control effort smoothness), per input.
