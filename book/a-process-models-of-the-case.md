# A Process models of the case studies

> The simulators of fuzzymbc (fuzzymbc.processes) implement the first-principles models of the first edition.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html

## Appendix A
Process models of the case studies

The simulators of fuzzymbc (fuzzymbc.processes) implement the first-principles models of the first edition. All share one interface: step(u, d) applies an input for one sampling period (zero-order hold), simulate(u, d) runs a sequence, steady_state(u, d) returns the equilibrium output, and to_control() exports the model as a python-control nonlinear I/O system. The output y[k] of simulate is measured at the beginning of period k, before u[k] acts.

### A.1 pH neutralization reactor

![Figure A.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web77x.svg)

Figure A.1. The pH neutralization reactor. The base flow is the manipulated input, the pH of the effluent the controlled output; the acid flow and concentration are disturbances.

Acetic acid (flow FHAC, concentration [HAC]in) is neutralized by sodium hydroxide (flow FNaOH, [NaOH]in) in a continuous stirred tank of volume V [[58](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@henson:1994)]. With the total acetate and sodium balances

Vd[HAC+AC−]dt=FHAC[HAC]in−(FHAC+FNaOH)[HAC+AC−],(A.1) Vd[Na+]dt=FNaOH[NaOH]in−(FHAC+FNaOH)[Na+],(A.2)

and the acid–base equilibria with electroneutrality, the hydrogen ion concentration solves

| [H+]3+[H+]2(Ka+[Na+])+[H+]([Na+]Ka−[HAC+AC−]Ka−Kw)−KwKa=0, | (A.3) |
|---|---|

and pH=−log ⁡10[H+]. Parameters (PHProcess): V=1000 l, FHAC=81 l/min, nominal FNaOH=515 l/min, [NaOH]in=0.05 mol/l, [HAC]in=0.32 mol/l, Ka=1.753⋅10−5, Kw=10−14; time in minutes, sampling time 0.2 min. The simulator reproduces the titration curve distributed with the first edition to 10−14.

### A.2 Electrical water heater

![Figure A.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web78x.svg)

Figure A.2. The electrical water heater. The heating signal is the manipulated input, the outlet temperature the controlled output; the water flow is a measured disturbance.

Water flows through a pipe pair heated by a cartridge. The heat balances of the cartridge (h), the water (w) and the wall (p),

VhρhCph∂Th∂t=Q(u)−α1A1(Th−Tw),(A.4)VwρwCpw∂Tw∂t+(FρCp)w∂Tw∂z=α1A1(Th−Tw)−α2A2(Tw−Tp),(A.5)VpρpCpp∂Tp∂t=α2A2(Tw−Tp)−αeAe(Tp−Te),(A.6)

are discretized into eight compartments of equal volume, with the heating power Q(u)=QM[u−sin ⁡(2πu)∕(2π)], a static nonlinearity of the heating signal u∈[0,1]. Parameters (WaterHeater, table [A.1]): the values of the first edition; the maximal power QM=2017 W, not printed in the first edition, makes the 35 steady states of the simulator coincide with those of the original Simulink model to machine precision. Disturbances: flow rate F (nominal 70 l/h), inlet temperature Tin=11.8°C, ambient temperature Te=21.6°C. The model is linear in the state, so it is discretized exactly; time in seconds, sampling time 2 s.

Table A.1. Parameters of the water-heater model.

| cartridge |  | water and wall |  |
|---|---|---|---|
| ρh | 3650 kg/m3 | ρw, Cpw | 1000 kg/m3, 4186 J/(kg K) |
| Cph | 1047 J/(kg K) | Vw | 1.16⋅10−4m3 |
| Ah | 2.41⋅10−2m2 | α2 | 1196.1 W/(m2K) |
| Vh | 4.82⋅10−5m3 | ρp, Cpp | 7850 kg/m3, 502 J/(kg K) |
| α1 | 316.3 W/(m2K) | Ap, Vp | 4.46⋅10−2m2, 7.37⋅10−5m3 |
| QM | 2017 W | Ae, αe | 5.36⋅10−2m2, 1015.9 W/(m2K) |

### A.3 Distillation column

![Figure A.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web79x.svg)

Figure A.3. The binary distillation column in LV configuration. Reflux and boilup are the manipulated inputs, the top and bottom impurities the controlled outputs; the feed flow and composition are disturbances.

Skogestad’s column A [[17](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@skogestad:1997)]: 41 stages including reboiler (stage 1) and total condenser (stage 41), feed at stage 21, relative volatility α=1.5, constant molar flows, no vapor holdup, linearized liquid dynamics. For stage i with holdup Mi and liquid composition xi,

dMidt=Li+1−Li+Vi−1−Vi(+F at the feed stage),(A.7)d(Mixi)dt=Li+1xi+1−Lixi+Vi−1yi−1−Viyi(+FzF),(A.8)yi=αxi1+(α−1)xi,Li=L0i+Mi−M0iτL,(A.9)

with the reboiler and condenser balances closed by B and D. In LV configuration the reflux L and the boilup V are the inputs, the condenser and reboiler levels are controlled by P controllers (Kc=10) on D and B. Nominal values (DistillationColumn): F=1 kmol/min, zF=0.5, L=2.70629, V=3.20629 kmol/min, M0i=0.5 kmol, τL=0.063 min; the nominal impurities are 1−xD=xB=0.01. Outputs y1=1−xD, y2=xB; time in minutes, sampling time 2 min.

### A.4 Liquid level processes

![Figure A.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web80x.svg)![Figure A.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web81x.svg)

Figure A.4. The liquid-level processes: the single tank with a square-root outflow (left) and the two cascaded tanks of the laboratory rig (right). The inflow is the manipulated input, the level the controlled output.

The single tank of the first edition (LiquidLevelTank) obeys Adh∕dt=F−ch with A=10 cm2, c=1, level 0≤h≤100 cm (overflow at the top) and inflow 0≤F≤15; its gain K=2h∕c and time constant T=2Ah∕c grow with the level. Sampling time 10 s.

The laboratory rig of examples [4.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-124038r6) and [14.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/14-adaptive-grey-box-predictive-control.html#x20-258001r1) (first edition, Examples 4.6 and 5.9) consisted of two cascaded tanks; its measured data are distributed with fuzzymbc (load_liquid_level_rig). The simulated counterpart (TwoTankSystem) is A1ḣ1=F−c1h1, A2ḣ2=c1h1−c2h2 with A1=A2=30, c1=c2=2; levels in percent.

### A.5 Hammerstein test system

![Figure A.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web82x.svg)

Figure A.5. The Hammerstein test system: a static input nonlinearity followed by first-order linear dynamics.

The first-order system of examples [3.8](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-91018r8), [4.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-124001r4) and [11.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-231017r2) (HammersteinSystem): y(k+1)=0.9y(k)+0.1f(u(k)), f(u)=3u2−5u+6, with the input restricted to [1,2], where f is monotone.
