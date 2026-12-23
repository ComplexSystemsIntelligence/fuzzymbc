# 1 Control, models and fuzzy systems

> This chapter prepares the ground for the whole book and assumes no previous knowledge of fuzzy systems.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/01-control-models-and-fuzzy-systems.html

## Chapter 1
Control, models and fuzzy systems

This chapter prepares the ground for the whole book and assumes no previous knowledge of fuzzy systems. It starts with the control task itself: what a controller has to achieve, which signals it works with, and how the classical loops and the PID controller do the job. It then asks what a controller needs to know about the process and introduces the three kinds of models that can give this knowledge: first-principles models, data-driven models and fuzzy models, together with the kinds of information they are built from. A short introduction to fuzzy logic follows: why it was invented, how it describes expert knowledge with fuzzy sets and rules, and how a rule base becomes a model of a process. The chapter closes with the two roles of a fuzzy system in a control loop, the ways a model is turned into a controller, the modeling workflow, and the aims and structure of the book. The precise definitions come in Chapters [2](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-420002) and [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003); here the aim is to see the whole picture.

### 1.1 The control task

A controller decides how to move the adjustable inputs of a process so that its outputs behave as desired. The tasks met in practice fall into a few classes, and it pays to name them, because each asks something different from the controller and from the model it uses.

- Regulation (disturbance rejection). The desired value is constant and the controller must keep the output there despite disturbances: the temperature of a reactor despite changes of the feed temperature, the level of a buffer tank despite a varying outflow. Most loops in the process industries are regulators.
- Servo control (set-point tracking). The desired value changes, by steps or along a trajectory, and the output has to follow: a batch reactor heated along a temperature profile, a distillation column moved to a new product purity when the production plan changes.
- Constrained operation. Every real input is limited: a valve cannot open more than fully, a heater has a maximum power, a pump a maximum speed, and often the rate of change is limited too. Outputs have safety and quality limits. A good controller respects these limits by design and does not merely clip its output.
- Multivariable control. Many processes have several inputs and several outputs that interact: in a distillation column the reflux and the boilup both change the top and the bottom purity. Controlling each output with its own loop leads to loops that fight each other.

Behind all four tasks lies the same requirement: the controller must anticipate how the process will respond to its moves. How it acquires this knowledge, by tuning on the plant or from a model, is the central question of this book. 

Example 1.1: A heated tank

Water flows through a tank with an electrical heater. The outlet temperature T is to be kept at a desired value. The heating power Q can be adjusted between 0 and 2 kW; the flow rate F changes with the demand of the consumer and the inlet temperature Tin with the season. In the language of the list above, keeping T constant while F and Tin vary is a regulation task; changing the desired temperature from 40 to 50 ∘C is a servo task; the power limits are constraints. The process is also nonlinear: at low flow the water stays longer in the tank, so the same change of Q changes T more and more slowly than at high flow. An electrical water heater with the same features (Appendix [A.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-273000A.2)) is one of the case studies of the book.

![Diagram](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web0x.svg)

Figure 1.1. The heated tank: the heating power is the manipulated input, the outlet temperature the controlled output, the flow and the inlet temperature are disturbances.

### 1.2 Signals and control loops

The same signals appear in every control problem, and the book uses one set of names for them (fig. [1.2]).

- The process (plant) is the system to be controlled.
- The manipulated input u (control signal) is the signal the controller adjusts: a valve position, a heating power, a pump speed.
- The controlled output y is the measured signal that should behave as desired: a temperature, a level, a concentration.
- Disturbances d act on the process without being manipulated: the feed composition, the ambient temperature, the demand of a consumer. Some can be measured (measured disturbances), others cannot.
- The reference (set point) r is the desired value of the output; the control error is e=r−y.
- Measurement noise corrupts the measured output; the controller sees y plus noise.

Controllers run on computers, so all signals are sampled: u(k) denotes the value at time kTs, where Ts is the sampling time and k an integer. Between samples the input is held constant. Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003) returns to sampling in detail.

![Figure 1.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web1x.svg)

Figure 1.2. The signals of a control problem. The controller adjusts the manipulated input; the output is measured with noise; disturbances act on the process, and some of them are measured.

#### Open loop, feedback and feedforward

How the controller uses these signals defines the basic control structures (fig. [1.3]).

An open-loop controller (fig. [1.3]a) computes the input from the reference alone. It would be enough if the process were perfectly known and undisturbed: the controller would compute the input that produces the desired output, which is the inverse of the process. In practice the model is never exact and disturbances are never zero, so an open-loop controller drifts away from the set point without noticing.

A feedback controller (fig. [1.3]b) measures the output and acts on the control error. Feedback corrects every deviation, whatever its cause, which is why it is the backbone of practical control. Its weakness is that it reacts only after the error has appeared, and that a too aggressive feedback makes the loop oscillate or even unstable.

When a disturbance can be measured before it affects the output, a feedforward path (fig. [1.3]c) compensates it in advance: when the flow through the heated tank increases, the heating power is raised at once, before the outlet temperature drops. Feedforward needs a model of how the disturbance and the input affect the output. It is combined with feedback, which removes what the feedforward could not predict.

![Figure 1.3](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web2x.svg)

Figure 1.3. The basic control loops. (a) An open-loop controller computesufrom the reference only and must know the process exactly. (b) A feedback controller acts on the control errore=r−yand corrects the effect of disturbances and model errors after they appear. (c) A measured disturbancedmis compensated by a feedforward term before it reaches the output; the feedback loop removes what is left.

### 1.3 The PID controller

The most widely used feedback controller combines three actions on the control error [[4](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@astrom:1995)]. In continuous time,

| u(t)=Kc(e(t)+1Ti∫ 0te(τ)dτ+Tdde(t)dt), | (1.1) |
|---|---|

with the controller gain Kc, the integral time Ti and the derivative time Td. Each term has a clear meaning (fig. [1.4]).

- The proportional (P) action moves the input in proportion to the present error. A larger gain gives a faster response, but a P controller alone leaves a steady-state error whenever the process needs a nonzero input to stay at the set point: the input is proportional to the error, so some error must remain to keep the input up.
- The integral (I) action accumulates the past error. As long as any error remains, the integral keeps changing the input, so in steady state the error is zero. A PI controller is the workhorse of process control. Too much integral action (a small Ti) makes the loop oscillate.
- The derivative (D) action reacts to the rate of change of the error, a crude prediction of its future: if the error is decreasing fast, the controller backs off before the output overshoots. A PD controller is faster and better damped than a P controller, but the derivative amplifies measurement noise and is therefore always filtered in practice.

In a computer the controller is implemented in discrete time. The velocity (incremental) form computes the change of the input at every sample,

| Δu(k)=u(k)−u(k−1)=Kc(Δe(k)+TsTie(k)+TdTs(Δe(k)−Δe(k−1))), | (1.2) |
|---|---|

where Δe(k)=e(k)−e(k−1) is the change of the error, and adds it to the previous input. Without the derivative term, Δu(k) depends only on the error e(k) and its change Δe(k); these two signals will reappear as the inputs of a fuzzy controller in Section [1.7].

![Figure 1.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web3x.svg)

Figure 1.4. The PID controller in a feedback loop. The proportional action responds to the present error, the integral action to its past, the derivative action to its trend.

What the PID controller knows about the process. A PID controller contains no explicit model, but its three parameters encode one: tuning rules such as those of Ziegler and Nichols or the modern rules based on a first-order-plus-dead-time model [[4](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@astrom:1995)] compute Kc, Ti and Td from the gain, the time constant and the dead time of the process. The controller is therefore tuned for one operating point. If the process changes its gain and its speed when the operating point changes, the same controller becomes sluggish in one region and oscillating in another. This is the starting point for model-based control.

### 1.4 Why control needs models

Many processes are nonlinear: how strongly and how fast the output responds to the input depends on where the process operates. A neutralization reactor is extremely sensitive to the flow of the base near pH 7 and almost insensitive at pH 3 or pH 11; a tank drains faster when it is full; the heated tank of example [1.1] responds more slowly at low flow. The steady-state characteristic, the output reached after the transients have died out as a function of a constant input, is then curved, and its slope, the gain, changes along the curve (fig. [1.5]).

![Figure 1.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web4x.svg)

Figure 1.5. A nonlinear steady-state characteristic and its local linear models. Around each operating point the process behaves like a linear system, but the slope (the gain) changes by an order of magnitude between the points. A single linear model, and a PID controller tuned from it, cannot be right everywhere.

There are two classical answers. The first keeps a simple controller and adjusts its parameters with the operating point (gain scheduling): a PID controller is tuned at several operating points and its parameters are interpolated in between. The second gives the controller a nonlinear model of the process and lets it compute its moves from the model at every sample (model-based control). Both answers need a description of how the local behavior of the process changes over its operating range. Before we see how a fuzzy model provides such a description, we look at the kinds of models available.

### 1.5 Three kinds of process models

A model of a process is a mathematical description that predicts the outputs from the inputs. Models differ in where their structure and their parameters come from, and three families cover the methods used for control (fig. [1.6]).

![Figure 1.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web5x.svg)

Figure 1.6. Three kinds of process models. (a) A first-principles model takes its structure from physical laws and has few parameters. (b) A data-driven model is a flexible generic function fitted to data. (c) A fuzzy model takes its structure, the operating regions and the form of the local models, from knowledge and its parameters from data and constraints; its rules can be read.

First-principles models. Balance equations of mass, energy and momentum, reaction kinetics and thermodynamic equilibria describe how the process works. The resulting differential equations have a physical meaning, extrapolate well and have few parameters. Their parameters, however (heat-transfer coefficients, rate constants), are uncertain, and a complete first-principles model of an industrial process is expensive to build and to maintain. For the heated tank of example [1.1] the energy balance gives

| VρcpdTdt=Fρcp(Tin−T)+Q−UA(T−Tamb), | (1.3) |
|---|---|

a model whose structure is certain but whose heat-loss coefficient UA must be estimated.

Data-driven models. When the physics is unknown or too complex, a generic flexible function (a polynomial, a neural network, a kernel model) is fitted to recorded inputs and outputs. Data are cheap and specific to the plant at hand, and nothing needs to be understood in advance. The price is that the model is only as good as the data: it covers only the operating conditions that occurred, it may behave arbitrarily outside them, and its parameters have no meaning an engineer could check.

Fuzzy models. A fuzzy model divides the operating range into overlapping regions, describes the process in each region by a simple local model, and blends the local models smoothly. In words, its rules read like “if the flow is low then the temperature responds slowly with a large gain”. The structure, which variables define the regions and what form the local models have, can come from process knowledge; the parameters of the local models can be estimated from data under constraints that express physical knowledge. A fuzzy model therefore sits between the two other families: it is a grey-box model (fig. [1.7]).

![Figure 1.7](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web6x.svg)

Figure 1.7. White-box, grey-box and black-box models. Fuzzy models occupy the middle of the scale: their rules can be written or checked by an expert and constrained with physical knowledge, while their parameters are estimated from data.

#### What information is available

A model for control is rarely built from one source alone. Three kinds of information are typically at hand, and the art of modeling is to combine them.

- Measured data: the recorded inputs, outputs and disturbances, from normal operation or from dedicated experiments. Data from normal operation are plentiful but poor in information, because the controller keeps the process near a few set points; dedicated experiments with well-designed input signals are more informative but cost production time.
- Physical knowledge: balance equations, the steady-state characteristic measured or computed for a range of inputs, the sign of a gain, a known dead time, the fact that the process is stable. Such knowledge is often partial: the structure is known but not all parameters, or the steady state is known but not the dynamics.
- Expert and qualitative knowledge: what operators and engineers know without equations. “The temperature rises with the heating power”, “the response is slower at low flow”, “above 80 % valve opening nothing changes any more”. Such statements are imprecise but reliable, and they constrain a model exactly where data are missing.

Fuzzy models are well suited to combining these sources, because each source has a natural place in them: qualitative knowledge in the rules, physical knowledge in the structure and as constraints on the parameters, data in the estimation of the parameters. Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) shows how.

### 1.6 Fuzzy logic in a nutshell

Why fuzzy sets were invented. Human knowledge is expressed in words whose meaning has no sharp boundary. “The water is hot”, “the flow is low”, “the level rises fast”: nobody can say at which temperature water starts to be hot, yet everybody uses the word correctly and acts on it. Classical set theory cannot represent such concepts: an element either belongs to a set or it does not, so “hot” would have to start at a sharp threshold, and 49.9 ∘C would be “not hot” while 50.0 ∘C is “hot”. In 1965 Lotfi Zadeh proposed fuzzy sets [[5](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@zadeh:1965)]: sets to which an element can belong to a degree between zero and one. The temperature 45 ∘C may belong to “hot” to degree 0.5, 55 ∘C to degree 1, 30 ∘C to degree 0. A fuzzy set thus describes the meaning of a word: it is a linguistic concept made precise enough to compute with, without pretending to a sharpness it does not have (fig. [1.8]).

![Figure 1.8](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web7x.svg)

Figure 1.8. The concept “hot water” as a classical set (a) and as a fuzzy set (b). The fuzzy set expresses that the word has a gradual boundary; its membership function gives the degree to which each temperature is hot.

Rules and fuzzy logic. Knowledge about how to act is expressed in if–then rules whose conditions and conclusions are such words: “if the water is cold then open the hot tap much”. Fuzzy logic gives these rules a computational meaning. A measured value satisfies the condition of each rule to some degree, several rules fire at the same time with different strengths, and their conclusions are combined in proportion to these strengths. The output therefore changes smoothly with the input, instead of jumping when one rule takes over from another. Fuzzy logic is not a vague logic: it is a precise calculus for imprecise concepts.

From expert controllers to fuzzy models. The first applications of fuzzy logic were controllers. In 1975 Mamdani and Assilian controlled a laboratory steam engine with a set of linguistic rules obtained from an operator [[6](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@mamdani:1975)]; in the 1980s fuzzy controllers ran cement kilns, trains and consumer products. These controllers encode what an operator does. In 1985 Takagi and Sugeno proposed a different kind of rule whose conclusion is not a word but a formula, a local model [[7](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@takagi:1985)]: “if the flow is low thenT(k+1)=0.95T(k)+0.8Q(k)”. A set of such rules describes how the process behaves: it is a model. The conditions say where each local model is valid, the conclusions what the process does there, and fuzzy logic blends the local models into one smooth nonlinear model (fig. [1.9]). This is the kind of fuzzy model used throughout this book.

![Figure 1.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web8x.svg)

Figure 1.9. The idea of a Takagi–Sugeno fuzzy model. Three rules “ifxis low/medium/high then use local model 1/2/3” cover the input range; where the fuzzy sets overlap, the local models are blended, and the result is one smooth nonlinear model.



Example 1.2: A fuzzy model of the heated tank in words

An engineer who knows the heated tank of example [1.1] can describe its steady state with three rules on the flow rate:

- if the flow is low, then the temperature rise is large: about 2.4 ∘C per 100 W of heating;
- if the flow is medium, then the temperature rise is about 1.2 ∘C per 100 W;
- if the flow is high, then the temperature rise is small: about 0.8 ∘C per 100 W.

The words low, medium and high are fuzzy sets on the flow axis, like those of fig. [1.9]. At a flow that is “between low and medium” both of the first two rules apply, and the model blends their gains, for example to 1.8 ∘C per 100 W. Three readable statements thus define a nonlinear model of the gain over the whole flow range. Chapter [2](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-420002) turns such statements into formulas and into Python code, and Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) shows how the numbers in the rules can be estimated from measured data while the rules keep their meaning.

### 1.7 Two roles of a fuzzy system in a control loop

A fuzzy system is a map from some inputs to an output defined by if–then rules. It can enter a control loop in two very different roles (fig. [1.10]).

![Figure 1.10](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web9x.svg)

Figure 1.10. The two roles of a fuzzy system in control. (a) A fuzzy controller: the inputs of the rule base are the control error and its change, the output is the change of the manipulated input, which is summed up (1∕(1−q−1)) into the input; the rules encode the operator’s strategy. (b) A fuzzy model: the inputs are past values of the process input and output (q−1is a delay of one sample), the output is the prediction of the current output; the rules encode how the process behaves. The model is then used to design or to compute the controller.

The fuzzy system as the controller. In the first applications of fuzzy logic the rule base was the controller. Its inputs are the control error e(k) and its change Δe(k), its output the change of the input Δu(k), which is accumulated into u(k) (fig. [1.10]a). These are exactly the signals of the velocity form of the PI controller ([1.2]), and a fuzzy controller of this kind is indeed a nonlinear PI controller whose “gains” change with the size of the error. The rules translate the strategy of a skilled operator: “if the error is large and positive and it does not decrease, increase the input strongly”. Such a controller needs no model, but it cannot be designed systematically either: its rules and membership functions are tuned on the plant, and nothing guarantees how it will behave at operating points or under disturbances that were not tried.

The fuzzy system as a model. In this book the fuzzy system mostly plays the second role (fig. [1.10]b): it describes the process. Its inputs are past values of the process input and output, and its output is the prediction of the current output. Its rules state how the process behaves in different regions of its operating range. Such a model can be identified from measured data, checked against what is known about the process, and validated before the loop is closed; a controller is then derived from it with the methods of control theory. Table [1.1] contrasts the two roles.

Table 1.1. Inputs and outputs of a fuzzy system in its two roles.

|  | fuzzy controller | fuzzy model |
|---|---|---|
| inputs | control errore(k), its changeΔe(k), sometimes the reference | past outputsy(k−1),…,y(k−na)and inputsu(k−nd),…, measured disturbances |
| output | change of the manipulated inputΔu(k)(oru(k)) | prediction of the process outputŷ(k) |
| rules describe | what the operator does | how the process behaves |
| built from | operator experience, tuning on the plant | data, first principles, process knowledge |
| validated by | closed-loop trials | comparison with process data, physical consistency |
|  |

### 1.8 From a model to a controller

Once a model of the process is available, there are several ways to turn it into a controller. Figure [1.11] shows the four structures that Part III develops for fuzzy models.

![Figure 1.11](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web10x.svg)

Figure 1.11. Four ways from a model to a controller. (a) The inverse of the model computes the input that is expected to produce the reference. (b) Internal model control adds a parallel model: the difference between process and model output corrects the reference, so model errors and disturbances do not cause steady-state offset. (c) Model predictive control predicts the output over a horizon and optimizes the future moves at every sample. (d) Parallel distributed compensation designs a local state-feedback gain for every rule of the model and blends them like the model blends its local models.

- Inverse-model control (fig. [1.11]a) uses the inverse of the model as the controller: the input is chosen so that the model output equals the reference. It is the most direct use of a model and works when the model is invertible and the process is stable (Chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010)).
- Internal model control (IMC, fig. [1.11]b) runs the model in parallel with the process. The model error, the difference between the measured and the predicted output, collects every disturbance and every model error; subtracting it from the reference makes the loop offset-free (Chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010)).
- Model predictive control (MPC, fig. [1.11]c) uses the model to predict the output over a future horizon and computes the sequence of moves that minimizes a cost, the deviation from the reference plus a penalty on large moves, subject to the limits of the actuators and the process. Only the first move is applied and the computation is repeated at the next sample. MPC handles constraints, delays and multivariable interactions in one framework and is the main subject of Part III.
- Parallel distributed compensation (PDC, fig. [1.11]d) exploits the structure of the fuzzy model itself: every rule is a local linear model, a state-feedback gain is designed for every rule, and the controller blends the gains with the same weights with which the model blends its rules. The stability of the closed loop can be proven with linear matrix inequalities (Chapter [15](https://complexsystemsintelligence.github.io/fuzzymbc/book/15-stability-analysis-and-parallel-distributed.html#x21-26000015)).

All four structures rely on the model in a specific way: the controller uses the model’s gains, its dynamics and, for the inverse, its monotonicity. A model that fits the data well can still have the wrong sign of a gain in a corner of the operating range, or an unstable local model where the process is stable; such a model gives a poor or dangerous controller. This is why the identification part of the book puts so much weight on prior knowledge.

### 1.9 The modeling workflow

Building a model for control is an iterative process (fig. [1.12]). It starts with the purpose of the model, because a model for predictive control needs good multi-step predictions and correct gains, while a model for fault detection needs to recognize abnormal behavior.

![Figure 1.12](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web11x.svg)

Figure 1.12. The modeling workflow. Prior knowledge shapes the experiment, the structure and, as constraints, the parameter estimation. Validation looks beyond the fit to the data: a model for control must also have the right gains, steady states and stability.

1.
Purpose and prior knowledge. What will the model be used for, which signals are available, what is known about the process?

2.
Experiment design. The input signal must excite the process over the whole operating range and at the relevant frequencies: steps of various amplitudes, held long enough to see the dynamics (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)).

3.
Structure. Which inputs and how many past values enter the model, which variables describe the nonlinearity, how many rules and where (Chapters [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003) and [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)).

4.
Parameters. The consequents of the rules are estimated by least squares, with prior knowledge as constraints (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)); the antecedents by clustering or grid partitioning (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)).

5.
Validation. The model is tested on data not used for identification, preferably in free-run simulation, and checked for physical consistency: steady-state curve, gains, stability of the local models.

### 1.10 Why fuzzy models

Fuzzy models are not the only nonlinear models used for control; neural networks, polynomial models, Gaussian processes and first-principles models compete with them. Their advantages for the tasks of this book are the following.

- Transparency. A Takagi–Sugeno model is a set of local linear models with explicit regions of validity. An engineer can read it, compare a local model with what is known about the process in that region, and correct it.
- Knowledge integration. Qualitative statements can be written as rules; quantitative knowledge (gains, stability, steady states) becomes constraints that are linear in the consequent parameters, so identification remains a quadratic program.
- Control-relevant structure. The local linear models connect fuzzy models to linear control theory: a model can be linearized at any point with one line of algebra, and gain scheduling, predictive control with local linearization and PDC follow naturally.
- Approximation power. With enough rules, fuzzy models approximate any continuous function on a bounded domain to any accuracy [[8](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@wang:1992)].

Their weaknesses must be known too. The number of rules of a grid partition grows exponentially with the number of variables in the conditions (the curse of dimensionality), which is why clustering methods and a careful choice of these variables matter (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)). And transparency is not automatic: a model identified only for accuracy can have rules that mean nothing (Section [2.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-570002.9)).

### 1.11 Aims and structure of the book

The book shows how to build fuzzy models that are good enough to be used inside a controller, and how to use them there. Its theme, already that of the first edition [[1](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2003)], is that data alone rarely give such models: prior knowledge must enter the identification, and the model structure must be chosen so that it can. This second edition is written around the open-source Python package fuzzymbc; every method of the text is implemented in it, every example shows the code that computes it, and every computed figure is produced by an example script that runs in a browser (Appendix [A.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/c-the-example-gallery.html#x24-278000C)).

![Figure 1.13](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web12x.svg)

Figure 1.13. The structure of the book. Part I builds the vocabulary: control loops, models, fuzzy systems, dynamic models. Part II identifies fuzzy models from data and prior knowledge. Part III designs controllers from them.

Part I, Foundations. Chapter [2](https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html#x6-420002) introduces fuzzy sets, rules and the two inference schemes (Mamdani and Takagi–Sugeno), the interpolation of local models, linearization and inversion, each with a worked example and the fuzzymbc code that computes it. Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003) leads from linear discrete-time models through operating points and local linear models to nonlinear and dynamic fuzzy models.

Part II, Identification. Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) poses the identification problem, derives least squares, compares global and local estimation of fuzzy models, makes the estimation recursive and builds prior knowledge into it; Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005) identifies the fuzzy sets and the structure, by grid partitioning and by fuzzy clustering; Chapters [6](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1500006)–[9](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1860009) treat Delaunay-based models, block-oriented and multivariable models, and online learning.

Part III, Control. Chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010) contrasts the rule-based fuzzy PI controller with model-based control and derives inverse-model and internal model control; Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011) develops model predictive control in detail, separating the framework from the DMC and GPC algorithms and leading from the prediction equations to nonlinear MPC; the remaining chapters extend it to multivariable and block-oriented models, to adaptive control with prior knowledge, and to stability analysis and parallel distributed compensation.

Data and examples. Two data sets of the book are measurements of real processes: the Box–Jenkins gas furnace [[3](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@box:1970)] and the liquid-level laboratory rig of the first edition. All other examples use simulators of first-principles models (Appendix [15.3.0.0.0](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-271000A)), and every figure made from simulated data is labeled “simulated data”. The notation is collected on page [13](https://complexsystemsintelligence.github.io/fuzzymbc/book/notation.html#x3-8000doc); it is the same in every chapter and in the code.

In a nutshell: Chapter [1]

- A controller regulates, tracks references, respects constraints and copes with interactions; feedback corrects errors after they appear, feedforward anticipates measured disturbances.
- A PID controller is tuned for one operating point; nonlinear processes change their gain and speed with the operating point, and a controller needs to know how.
- First-principles, data-driven and fuzzy models differ in where their structure and parameters come from; fuzzy models are grey-box models that combine knowledge and data.
- Fuzzy sets give words a gradual meaning; Takagi–Sugeno rules blend local models into one smooth nonlinear model.
- A fuzzy system can be the controller or a model of the process; this book mostly derives controllers from fuzzy models: inverse model, IMC, MPC and PDC.

### Questions

1.
Classify the tasks of the heated tank of example [1.1] into regulation, servo control and constrained operation. Which disturbance could be compensated by feedforward?

2.
Why does a P controller leave a steady-state error, and why does a PI controller not?

3.
Why does a PID controller tuned at pH 7 behave badly at pH 4 in a neutralization process? Sketch the steady-state characteristic and mark the gains.

4.
Name one piece of physical knowledge and one piece of qualitative knowledge about a process you know, and say how each could constrain a model.

5.
List the inputs of a fuzzy controller and of a fuzzy model of the same process. Which of the two can be validated without closing the loop?
