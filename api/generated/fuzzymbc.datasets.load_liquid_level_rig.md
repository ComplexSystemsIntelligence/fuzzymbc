> Liquid level laboratory rig, book Examples 4.4–4.6 (1400 samples, 2.5 s) — measured. regressors: [y(k), y(k-1), u(k), 1]; target: y(k+1) (level as a fraction of the tank height);

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.datasets.load_liquid_level_rig.html

# fuzzymbc.datasets.load_liquid_level_rig

fuzzymbc.datasets.load_liquid_level_rig()[[source]](https://complexsystemsintelligence.github.io/fuzzymbc/_modules/fuzzymbc/datasets.html#load_liquid_level_rig)

Liquid level laboratory rig, book Examples 4.4–4.6 (1400 samples, 2.5 s) — **measured**.

`regressors`: [y(k), y(k-1), u(k), 1]; `target`: y(k+1) (level as a fraction of the tank height); `firing`: memberships of the six rules defined on y(k) with cores `cores`; `steps`: three measured step responses (increments of the level after an input step at the levels `step_levels`).

## Examples using `fuzzymbc.datasets.load_liquid_level_rig`

!

[Grey-box identification of a liquid level process from measured data (book Examples 4.5–4.6)](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/03_prior_knowledge/plot_04_liquid_level_rig.html)

Grey-box identification of a liquid level process from measured data (book Examples 4.5–4.6)
