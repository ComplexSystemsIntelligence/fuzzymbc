"""Run every example script, save its figures as PDF and collect its computed results.

Usage:  python book/build_figures.py [examples/<section>/plot_xx.py ...]

* Figures go to ``book/figures/<section>/<script>_<n>.pdf`` (``\\exfig`` in the chapters).
* The ``RESULTS`` dictionary of every script is written to
  ``book/generated/results/<script>.json``; ``book/build_results.py`` turns
  all of them into ``book/generated/results.tex``, so that every number
  quoted in the text is the number the code computed (``\\res{key}``).
"""

from __future__ import annotations

import json
import os
import pathlib
import runpy
import sys
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
OUT = ROOT / "book" / "figures"
RES = ROOT / "book" / "generated" / "results"

plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 7.5,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 100, "savefig.dpi": 200})


def _plain(v):
    if isinstance(v, dict):
        return {str(k): _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if hasattr(v, "tolist"):
        return v.tolist()
    if isinstance(v, (bool, int, float, str)) or v is None:
        return v
    return float(v)


def build(script: pathlib.Path) -> list[pathlib.Path]:
    section = script.parent.name
    out_dir = OUT / section
    out_dir.mkdir(parents=True, exist_ok=True)
    RES.mkdir(parents=True, exist_ok=True)
    plt.close("all")
    cwd = os.getcwd()
    os.chdir(script.parent)
    try:
        ns = runpy.run_path(str(script), run_name="__main__")
    finally:
        os.chdir(cwd)
    written = []
    for n, num in enumerate(plt.get_fignums(), start=1):
        target = out_dir / f"{script.stem}_{n}.pdf"
        plt.figure(num).savefig(target, bbox_inches="tight")
        written.append(target)
    plt.close("all")
    if "RESULTS" in ns:
        (RES / f"{section}__{script.stem}.json").write_text(json.dumps(_plain(ns["RESULTS"]), indent=1))
    return written


def main(argv: list[str]) -> int:
    scripts = [pathlib.Path(a).resolve() for a in argv] if argv else sorted(EXAMPLES.glob("*/plot_*.py"))
    for script in scripts:
        t0 = time.time()
        try:
            files = build(script)
            print(f"{script.relative_to(ROOT)}: {len(files)} figure(s), {time.time() - t0:.0f} s", flush=True)
        except Exception as exc:  # keep going, report at the end
            print(f"FAILED {script}: {exc!r}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
