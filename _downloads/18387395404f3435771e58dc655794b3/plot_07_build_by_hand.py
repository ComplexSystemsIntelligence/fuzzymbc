r"""
Writing a Takagi–Sugeno model by hand
=====================================

A process engineer knows that the outlet temperature of a heater rises with
the heating power, and that the rise per unit power is larger at low flow
(the water stays longer in the heater). Three rules express this knowledge,
with the flow as scheduling variable and the power in the affine consequents:

* if the flow is low, then :math:`T = 15 + 0.040\,Q`;
* if the flow is medium, then :math:`T = 15 + 0.025\,Q`;
* if the flow is high, then :math:`T = 15 + 0.015\,Q`.

The example builds the model term by term, evaluates it, linearizes it and
inverts it for the power that gives 40 °C at a given flow, the questions a
controller will ask.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from fuzzymbc.fuzzy import Affine, FuzzySystem, LinguisticVariable, Rule
from fuzzymbc.plotting import PALETTE, PANNON_BLUE

# [snippet:byhand]
flow = LinguisticVariable.ruspini(
    "F", [40, 70, 100], labels=["low", "medium", "high"], unit="l/h"
)
rules = [
    Rule({"F": "low"}, Affine({"Q": 0.040}, 15.0)),
    Rule({"F": "medium"}, Affine({"Q": 0.025}, 15.0)),
    Rule({"F": "high"}, Affine({"Q": 0.015}, 15.0)),
]
heater = FuzzySystem([flow], rules, output="T", consequent_inputs=["Q"])
print(heater)
# [/snippet:byhand]

# [snippet:use]
from fuzzymbc import TSModel  # noqa: E402

model = TSModel.from_system(heater)  # columns: F (scheduling), Q (consequent)
T = model.predict([[55.0, 800.0]])  # 55 l/h, 800 W
J, d = model.linearize(
    [55.0, 800.0], method="lpv"
)  # local gains dT/dF, dT/dQ
Q40, ok = model.invert(40.0, [55.0, 800.0], index=1, bounds=(0, 1500))
print(
    f"T = {T[0]:.2f} °C, local gain dT/dQ = {J[0, 1]:.4f} K/W, "
    f"power for 40 °C: {Q40:.0f} W"
)
# [/snippet:use]

fig, axes = plt.subplots(1, 2, figsize=(10, 3.3))
flow.plot(ax=axes[0], xlim=(30, 110), colors=PALETTE)
axes[0].set_title("(a) the scheduling variable and its terms", fontsize=9)
Fg = np.linspace(30, 110, 81)
for j, Q in enumerate([300, 800, 1300]):
    X = np.column_stack([Fg, np.full_like(Fg, Q)])
    axes[1].plot(
        Fg, model.predict(X), color=PALETTE[j], lw=1.5, label=f"Q = {Q} W"
    )
axes[1].axhline(40, color=PANNON_BLUE, ls="--", lw=0.8)
axes[1].plot(55, model.predict([[55.0, Q40]])[0], "o", color="black")
axes[1].annotate(
    f"inverse: Q = {Q40:.0f} W",
    (55, 40),
    xytext=(62, 47),
    fontsize=8,
    arrowprops=dict(arrowstyle="->", lw=0.7),
)
axes[1].set_xlabel("F [l/h]")
axes[1].set_ylabel("T [°C]")
axes[1].set_title("(b) model output for three powers", fontsize=9)
axes[1].legend(fontsize=7)
fig.tight_layout()

RESULTS = {
    "hand_T": float(T[0]),
    "hand_gain": float(J[0, 1]),
    "hand_Q40": float(Q40),
}
print(RESULTS)
