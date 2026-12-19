# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
"""Data sets of the 2003 book and loaders of external benchmarks.

Every loader returns a :class:`Dataset` whose ``measured`` flag states
whether the data come from a real process (``True``) or from a simulation
(``False``); figures and the book label simulated data accordingly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib import resources

import numpy as np

__all__ = [
    "Dataset", "load_box_jenkins", "load_ph_identification", "load_ph_titration", "load_liquid_level_rig",
    "load_distillation_identification", "load_water_heater_steady_states", "load_water_heater_fh",
    "load_nonlinear_benchmark",
]


@dataclass
class Dataset:
    """A data set with provenance."""

    data: dict
    description: str
    measured: bool
    source: str
    sampling_time: float | None = None
    time_unit: str = "s"
    extra: dict = field(default_factory=dict)

    def __getitem__(self, key):
        return self.data[key]

    def __getattr__(self, key):
        try:
            return self.__dict__["data"][key]
        except KeyError as exc:
            raise AttributeError(key) from exc

    def keys(self):
        return self.data.keys()


def _load(name):
    with resources.files(__package__).joinpath("data", name).open("rb") as fh:
        z = np.load(fh)
        return {k: z[k] for k in z.files}


def load_box_jenkins() -> Dataset:
    """Box–Jenkins gas furnace (296 samples, 9 s): input gas flow rate, output CO2 concentration (%).

    Measured data (Box & Jenkins, *Time Series Analysis*, 1970, series J);
    book Examples 4.8 and 4.9.
    """
    d = _load("box_jenkins.npz")
    return Dataset(d, "Box-Jenkins gas furnace: u = methane feed rate, y = CO2 concentration in the outlet gas",
                   True, "G.E.P. Box, G.M. Jenkins, Time Series Analysis, Forecasting and Control (1970), series J",
                   9.0, "s")


def load_ph_identification() -> Dataset:
    """Identification data of the pH process (2500 samples, 0.2 min), book Examples 3.1 and 4.10.

    Simulated with the first-principles model of Appendix A.1 (``ph``: pH(k),
    ``f_naoh``: F_NaOH(k), ``ph_next``: pH(k+1)) by the original MATLAB code.
    """
    return Dataset(_load("ph_identification.npz"), "pH(k), F_NaOH(k) -> pH(k+1) identification data", False,
                   "simulated by the MATLAB code of the 2003 book (Appendix A.1 model)", 0.2, "min")


def load_ph_titration() -> Dataset:
    """Steady-state titration curve of the pH process (101 points), simulated."""
    return Dataset(_load("ph_titration.npz"), "steady-state pH vs F_NaOH", False,
                   "steady states of the Appendix A.1 model", None, "min")


def load_liquid_level_rig() -> Dataset:
    """Liquid level laboratory rig, book Examples 4.4–4.6 (1400 samples, 2.5 s) — **measured**.

    ``regressors``: [y(k), y(k-1), u(k), 1]; ``target``: y(k+1) (level as a
    fraction of the tank height); ``firing``: memberships of the six rules
    defined on y(k) with cores ``cores``; ``steps``: three measured step
    responses (increments of the level after an input step at the levels
    ``step_levels``).
    """
    return Dataset(_load("liquid_level_rig.npz"), "measured data of the laboratory liquid level process", True,
                   "laboratory rig, University of Veszprém / TU Delft (1999), data distributed with the 2003 book",
                   2.5, "s")


def load_distillation_identification() -> Dataset:
    r"""Closed-loop identification data of the distillation column (10 000 samples, 2 min), Example 4.3.

    ``u``: reflux and boilup [L, V]; ``y``: top and bottom impurities
    [1 - x_D, x_B]; ``reference``: the randomly generated set points of the
    PI loops used during the experiment; ``setpoint``: the reference
    sequence of the MPC experiment of Example 5.5. Simulated with
    Skogestad's column A model.

    The original file stores :math:`\mathbf y(k+1)` and :math:`\mathbf u(k)`
    in the same row; the loader shifts the inputs so that ``u[k]`` acts on
    ``y[k+1]`` (the convention of the package, :math:`n_k=1`). With this
    alignment the local estimates reproduce the coefficients of the book's
    MATLAB model (``fmodel.mat``) to five digits (see the test-suite).
    """
    d = _load("distillation_identification.npz")
    d["u"], d["y"] = d["u"][1:], d["y"][:-1]
    d["reference"] = d["reference"][1:]
    return Dataset(d, "closed-loop identification experiment, LV column",
                   False, "simulated by the MATLAB code of the 2003 book (Appendix A.3 model)", 2.0, "min")


def load_water_heater_steady_states() -> Dataset:
    """Steady-state outlet temperatures of the water heater for 7 heating signals x 5 flow rates (simulated)."""
    return Dataset(_load("water_heater_steady_states.npz"), "T_out[F, u] steady-state table", False,
                   "original Simulink model of the 2003 book (stacgen.m)", None, "s")


def load_water_heater_fh() -> Dataset:
    """Identification data of the fuzzy Hammerstein water-heater model (501 samples, 2 s), Example 4.13 (simulated)."""
    return Dataset(_load("water_heater_fh.npz"), "heating signal u and outlet temperature T_out", False,
                   "original Simulink model of the 2003 book (rundatagen.m)", 2.0, "s")


def load_nonlinear_benchmark(name: str = "Cascaded_Tanks", **kwargs):
    """Benchmarks of nonlinearbenchmark.org through the ``nonlinear-benchmarks`` package (optional).

    ``name`` is a function of that package, e.g. ``"Cascaded_Tanks"``,
    ``"Silverbox"``, ``"WienerHammerBenchMark"``, ``"EMPS"``. Returns the
    ``(train, test)`` objects of the package (with ``u``, ``y``,
    ``sampling_time``). Requires ``pip install nonlinear-benchmarks`` and
    internet access on first use.
    """
    try:
        import nonlinear_benchmarks as nlb
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise ImportError("install the optional dependency: pip install nonlinear-benchmarks") from exc
    return getattr(nlb, name)(**kwargs)
