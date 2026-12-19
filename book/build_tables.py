"""Write LaTeX tables from structured example results (book/generated/table_*.tex)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
RES = ROOT / "generated" / "results"

def ex53():
    d = json.loads((RES / "10_predictive_control__plot_01_sixteen_configurations.json").read_text())
    rows = sorted(d["ex53_table"], key=lambda r: (r["identification"], r["linearization"], r["free_response"], r["IMC"]))
    best = min(r["MSE"] for r in rows)
    lines = [r"\begin{table}[htbp]\centering\small",
             r"\caption{The sixteen configurations of the fuzzy predictive controller for the Hammerstein system (Example~5.3): mean squared tracking error. The best value is set in bold; the last row is the full nonlinear MPC.}",
             r"\label{tab:ex53}", r"\begin{tabular}{llllr}", r"\toprule",
             r"identification & linearization & free response & model-error comp. & MSE\\", r"\midrule"]
    for r in rows:
        m = f"{r['MSE']:.4f}"
        if abs(r["MSE"] - best) < 1e-12:
            m = r"\textbf{" + m + "}"
        lines.append(f"{r['identification']} & {r['linearization'].upper() if r['linearization']=='lpv' else r['linearization']} & {r['free_response']} & {'yes' if r['IMC'] else 'no'} & {m}\\\\")
    nm = d.get("ex53_nmpc")
    lines += [r"\midrule", f"\\multicolumn{{4}}{{l}}{{nonlinear MPC (Gauss--Newton SQP)}} & {nm:.4f}\\\\" if nm is not None else "",
              r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    (ROOT / "generated" / "table_ex53.tex").write_text("\n".join(lines) + "\n")

if __name__ == "__main__":
    ex53()
