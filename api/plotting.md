> Plotting helpers with the visual identity shared by the ComplexSystemsIntelligence packages. Colors: the Okabe–Ito color-blind-safe palette (PALETTE, same order as in fuzzyclust.plotting);

Source: https://complexsystemsintelligence.github.io/fuzzymbc/api/plotting.html

# `fuzzymbc.plotting`

Plotting helpers with the visual identity shared by the ComplexSystemsIntelligence packages.

Colors: the Okabe–Ito color-blind-safe palette (`PALETTE`, same order as in [`fuzzyclust.plotting`](https://complexsystemsintelligence.github.io/fuzzyclust/api/plotting.html#module-fuzzyclust.plotting)); the reference signal is drawn in gray, the constraints dashed. Every figure built from simulated data can be tagged with [`tag_data_source()`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source), so that measured and simulated results are never confused.

Membership functions, surfaces, predictions, closed loops and MMF partitions.

## Functions

| [`plot_memberships`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_memberships.html#fuzzymbc.plotting.plot_memberships)(partition[, x, ax, labels, ...]) | Membership functions of a [`Partition`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.membership.Partition.html#fuzzymbc.membership.Partition). |
|---|---|
| [`plot_surface`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_surface.html#fuzzymbc.plotting.plot_surface)(f, xlim, ylim[, ax, n, data, ...]) | Surface of a two-input function `f(X)->y` (e.g. `model.predict`). |
| [`plot_closed_loop`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_closed_loop.html#fuzzymbc.plotting.plot_closed_loop)(results[, output_names, ...]) | Outputs (with references) and inputs of one or more [`ClosedLoopResult`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.control.ClosedLoopResult.html#fuzzymbc.control.ClosedLoopResult). |
| [`plot_mmf_partition`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_mmf_partition.html#fuzzymbc.plotting.plot_mmf_partition)(model[, ax, ...]) | Delaunay partition of a 2-D [`MMFModel`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.mmf.MMFModel.html#fuzzymbc.mmf.MMFModel) (simplices, nodes, optional steady-state curve). |
| [`tag_data_source`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.tag_data_source.html#fuzzymbc.plotting.tag_data_source)(ax, measured[, loc]) | Write "measured data" or "simulated data" in a corner of the axes. |
| [`plot_prediction`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.plot_prediction.html#fuzzymbc.plotting.plot_prediction)(t, y, predictions[, ax, ...]) | Measured output and model predictions (one line per entry of `predictions`). |

## Constants

| [`PALETTE`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PALETTE.html#fuzzymbc.plotting.PALETTE) | Okabe–Ito color-blind-safe palette, fixed assignment order. |
|---|---|
| [`PANNON_BLUE`](https://complexsystemsintelligence.github.io/fuzzymbc/api/generated/fuzzymbc.plotting.PANNON_BLUE.html#fuzzymbc.plotting.PANNON_BLUE) | str(object='') -> str str(bytes_or_buffer[, encoding[, errors]]) -> str |
