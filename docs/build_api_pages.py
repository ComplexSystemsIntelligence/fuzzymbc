"""Generate docs/api/*.rst (autosummary stubs) from the public API of every sub-package."""

from __future__ import annotations

import importlib
import inspect
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "api"
ROOT.mkdir(exist_ok=True)

SECTIONS = [
    ("fuzzymbc.ts", "Takagi--Sugeno models", "Grid and clustering-based TS models, local/global/combined consequent estimation, linearization and inversion."),
    ("fuzzymbc.mmf", "Delaunay-based (MMF) models", "Multivariate membership functions on a Delaunay partition, node insertion, gradient, stability and gain constraints."),
    ("fuzzymbc.membership", "Membership functions and antecedents", "Trapezoidal and Gaussian fuzzy sets, Ruspini partitions, grid and Gaussian rule antecedents."),
    ("fuzzymbc.dynamic", "Dynamic models", "ARX models, fuzzy NARX, hybrid fuzzy convolution models, fuzzy Hammerstein models."),
    ("fuzzymbc.identify", "Identification", "Constrained least squares, prior-knowledge constraints, OLS structure selection, evolving TS, gradient-trained TSK."),
    ("fuzzymbc.analysis", "Analysis", "Rule poles, operating-point analysis, common Lyapunov functions and PDC gains by LMIs."),
    ("fuzzymbc.control", "Controllers", "Inverse-model control, PCC, fuzzy and linear MPC, DMC, nonlinear MPC, FH-MPC, adaptive MPC, PDC, PI; closed-loop simulation."),
    ("fuzzymbc.processes", "Process simulators", "pH reactor, water heater, distillation column, tanks and the Hammerstein test system."),
    ("fuzzymbc.datasets", "Data sets", "Measured and simulated data of the book examples, nonlinear benchmarks."),
    ("fuzzymbc.plotting", "Plotting helpers", "Membership functions, surfaces, predictions, closed loops and MMF partitions."),
]


def kind(obj):
    if inspect.isclass(obj):
        return "class"
    if callable(obj):
        return "function"
    return "data"


def main():
    index = ["API reference", "=" * 13, "", "The public API of ``fuzzymbc`` by sub-package. Every estimator follows the scikit-learn conventions (``fit`` / ``predict`` / ``predict_proba`` / ``transform``); the notation of the docstrings is the one of the :doc:`book <../book>`.", "", ".. toctree::", "   :maxdepth: 1", ""]
    for modname, title, blurb in SECTIONS:
        mod = importlib.import_module(modname)
        names = list(getattr(mod, "__all__", []))
        classes = [n for n in names if kind(getattr(mod, n)) == "class"]
        funcs = [n for n in names if kind(getattr(mod, n)) == "function"]
        data = [n for n in names if kind(getattr(mod, n)) == "data"]
        slug = modname.split(".")[-1]
        lines = [f"``{modname}``", "=" * (len(modname) + 4), "", f".. currentmodule:: {modname}", "", f".. automodule:: {modname}", "   :no-members:", "", blurb, ""]
        for heading, items, tmpl in [("Classes", classes, "autosummary/class.rst"), ("Functions", funcs, "autosummary/function.rst"), ("Constants", data, None)]:
            if not items:
                continue
            lines += [heading, "-" * len(heading), "", ".. autosummary::", "   :toctree: generated/"]
            if tmpl:
                lines.append(f"   :template: {tmpl}")
            lines.append("")
            lines += [f"   {n}" for n in items]
            lines.append("")
        (ROOT / f"{slug}.rst").write_text("\n".join(lines))
        index.append(f"   {slug}")
    (ROOT / "index.rst").write_text("\n".join(index) + "\n")
    print("api pages written")


if __name__ == "__main__":
    main()
