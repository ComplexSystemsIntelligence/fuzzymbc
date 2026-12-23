# 2 Fuzzy systems and their Python representation

> This chapter introduces the building blocks of every fuzzy model and, side by side, the Python objects of fuzzymbc that represent them.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/02-fuzzy-systems-and-their-python.html

## Chapter 2
Fuzzy systems and their Python representation

This chapter introduces the building blocks of every fuzzy model and, side by side, the Python objects of fuzzymbc that represent them. It starts with the question that fuzzy sets answer: how can words with a gradual meaning be used in computation? It then defines fuzzy sets and membership functions, linguistic variables, the operations that combine them, and rules and rule bases. Two inference schemes turn a rule base into a computation: the Mamdani scheme, illustrated with the everyday task of adjusting a shower, and the Takagi–Sugeno scheme, illustrated with a model of a water heater written by hand. The second half of the chapter looks at the Takagi–Sugeno model from the angle that matters for control: it interpolates local models, and this interpolation decides how the model can be read, linearized and inverted. Every concept comes with a worked example and the code that computes it. The chapter closes with the trade-off between accuracy and interpretability and with the representation of identified models. Everything here is static: the inputs of the model are just numbers; Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003) will feed it with past inputs and outputs of a dynamic process.

### 2.1 Why fuzzy sets?

Engineers describe processes in words long before they write equations. “The level is high”, “the flow is low”, “the response is slow at low load”, “if the temperature rises fast, reduce the heating”: such statements carry real knowledge, and operators act on them every day. What they have in common is that their key words have no sharp boundary. There is no level at which the tank suddenly becomes “high”; the concept fades in gradually.

Classical mathematics represents a concept by a set: the set of high levels, the set of low flows. A classical set, however, forces a sharp boundary. If “high” means “above 1.5 m”, then 1.49 m is not high and 1.50 m is, which contradicts how the word is used, and any rule built on it switches abruptly at the threshold. A controller built from such rules jumps from one action to another when the measurement crosses the threshold, and a model built from them is discontinuous.

Lotfi Zadeh’s answer, in 1965, was to let membership be a matter of degree [[5](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@zadeh:1965)]. A fuzzy set assigns to every element a number between zero and one: the degree to which the element belongs to the set. The level 1.2 m may be high to degree 0.3, the level 1.6 m to degree 0.9. Fuzzy set theory is thus an extension of classical set theory: a classical set is the special fuzzy set whose degrees are only zero and one, and every operation on fuzzy sets reduces to the classical one in that case.

Three features of fuzzy sets matter for this book.

- Fuzzy sets carry meaning. A fuzzy set is attached to a word, “high”, “low”, “warm”, and its membership function says what the word means in a given context. A model built from fuzzy sets can therefore be read: its rules are statements an engineer can check.
- Fuzzy sets express gradual change, not chance. The degree of membership is not a probability. That 1.2 m is high to degree 0.3 does not mean that the level is high with probability 0.3; the level is known exactly, and the degree says how well the word “high” describes it. Fuzziness models the vagueness of concepts, probability the uncertainty of events.
- Overlapping sets give smooth models. Because neighboring fuzzy sets overlap, a value belongs to several of them at once, and rules attached to them act together. Moving from one region to the next shifts the weight gradually from one rule to the next, so a fuzzy model changes smoothly where a rule-based model with sharp sets would jump.

The rest of the chapter makes these ideas precise.

### 2.2 Fuzzy sets and membership functions

Definition 2.1 (Fuzzy set). A fuzzy set A on the universe X is defined by its membership function μA:X→[0,1]; μA(x) is the degree to which x belongs to A.

![Figure 2.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web13x.svg)

Figure 2.1. A crisp and a fuzzy set “warm”. The fuzzy set has a core, where the membership is one, a support, where it is positive, andα-cuts, the intervals where it is at least α. A temperature of 46∘C is warm to degree one, 30∘C to degree 1∕3.

Three properties of a membership function are used again and again (fig. [2.1]b):

- the core, {x:μA(x)=1}, the values that fully belong to A;
- the support, {x:μA(x)>0}, the values that belong to A to some degree;
- the α-cut, {x:μA(x)≥α}, for 0<α≤1.

A fuzzy set is normal if its core is not empty and convex if all its α-cuts are intervals. All fuzzy sets of this book are normal and convex, and each has a peak (the center of its core), the single most typical value that represents it.

Membership function types. Any function into [0,1] can serve as a membership function, but a few parametric families cover nearly all applications (fig. [2.2]).

- Triangular tri(x;a,b,c): zero outside [a,c], one at b, linear in between. Simple, and with matching neighbors it gives the partitions of unity used for interpolation.
- Trapezoidal trap(x;a,b,c,d): a triangle with a flat core [b,c]. With a=b=−∞ it becomes an open left shoulder (one for all small values), with c=d=∞ an open right shoulder; the outermost terms of a partition are usually shoulders.
- Gaussian exp ⁡(−12(x−v)2∕σ2): smooth, never zero, with center v and width σ. Fuzzy clustering produces Gaussian sets (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)).
- Generalized bell 1∕(1+|(x−v)∕a|2b) and sigmoid 1∕(1+e−s(x−v)): smooth sets with a flat top or with an open shoulder.
- Singleton: membership one at a single point x0 and zero elsewhere. Singletons represent crisp numbers in the fuzzy framework; they are the outputs of the simplest fuzzy models.

![Figure 2.2](https://complexsystemsintelligence.github.io/fuzzymbc/book/figures/00_fuzzy_systems/plot_01_membership_functions_1.png)

Figure 2.2. The six membership function classes of fuzzymbc.fuzzy, with their parameters.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/fuzzymbc/blob/gh-pages/notebooks/auto_examples/00_fuzzy_systems/plot_01_membership_functions.ipynb)[Example `plot_01_membership_functions.py` in the gallery](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_01_membership_functions.html)

Membership functions in fuzzymbc. Each family is a class of fuzzymbc.fuzzy (table [2.1]). A membership function object is called like a function on numbers or arrays, and it knows its derivative, its core, support and peak: mf(x) returns the degrees, mf.derivative(x) the slope dμ∕dx (exact for the piecewise linear and the Gaussian sets), mf.params the parameters as a dictionary, mf.core, mf.support, mf.peak and mf.alpha_cut(alpha) the properties above, and mf.label the word the set stands for.

Table 2.1. Membership function classes of fuzzymbc.fuzzy.

| class | parameters | remark |
|---|---|---|
| Triangular(a, b, c) | feeta,c, peakb | piecewise linear |
| Trapezoidal(a, b, c, d) | feeta,d, core[b,c] | ±∞for shoulders |
| Gaussian(center, sigma) | centerv, widthσ | smooth, never zero |
| GeneralizedBell(a, b, center) | width, steepness, center | flat top |
| Sigmoid(slope, center) | slopes, centerv | open shoulder |
| Singleton(value) | the pointx0 | crisp value, Mamdani outputs |

### 2.3 Linguistic variables and fuzzy partitions

A linguistic variable is a variable whose values are described by words: the variable “temperature” with the linguistic terms “cold”, “cool”, “warm” and “hot”, each term being a fuzzy set on the range of temperatures. The collection of the terms is the fuzzy partition of the variable. To fuzzify a crisp value means to compute its membership in every term.

Definition 2.2 (Ruspini partition). The fuzzy sets A1,…,An form a Ruspini partition (a fuzzy partition of unity) of the interval [xmin ⁡,xmax ⁡] if ∑ ⁡j=1nμAj(x)=1 for every x in the interval [[9](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@ruspini:1969)].

Triangles whose feet are the peaks of their neighbors form a Ruspini partition, and at every point at most two of them are nonzero. This property is what makes the simplest fuzzy models perform linear interpolation (Section [2.8]). Gaussian partitions are smooth but not of unity; they are normalized during inference. In fuzzymbc a LinguisticVariable has a name, a list of terms, a universe and a unit; it is created term by term, LinguisticVariable(name, [Triangular(...), ...]), or with one of the factories ruspini(name, peaks, labels) (triangles with open shoulders), uniform(name, lo, hi, n) (equidistant peaks) and gaussian(name, centers, sigmas, labels). Its method membership(x) returns an array with one column per term, fuzzify(x) a dictionary for one value, is_ruspini() tests the partition of unity, and a term is reached by its label, T["warm"]. 

Example 2.1: Fuzzifying a temperature

The water temperature of a shower is described by four words, cold, cool, warm and hot, with typical values 20, 35, 50 and 65∘C. A Ruspini partition with these peaks is built and the measured temperature of 47∘C is fuzzified:

```
mfs = [
    Triangular(2, 4, 6),
    Trapezoidal(1, 3, 5, 8),
    Gaussian(5, 1.2),
    GeneralizedBell(2, 3, 5),
    Sigmoid(2.0, 5),
    Singleton(5),
]
T = LinguisticVariable.ruspini(
    "T", [20, 40, 60, 80], labels=["cold", "cool", "warm", "hot"], unit="°C"
)
print(
    T.fuzzify(47.0)
)  # {’cold’: 0.0, ’cool’: 0.65, ’warm’: 0.35, ’hot’: 0.0}

```

The result says that 47∘C is cool to degree 0.6500 and warm to degree 0.3500, and not cold or hot at all; the two degrees add up to one, as in every Ruspini partition. Figure [2.3]a shows the partition and the two degrees; panel (b) uses Gaussian terms instead, for which every temperature belongs to every term to some, possibly tiny, degree.

!

Figure 2.3. Two fuzzy partitions of the same variable: (a) a Ruspini partition of triangles with open shoulders at the ends, (b) Gaussian sets. The value47∘C is fuzzified into its membership degrees in the four terms.

### 2.4 Combining fuzzy sets: and, or, not

The conditions of a rule are combined with and and or. For classical sets these are the intersection and the union; for fuzzy sets they must produce a degree from two degrees. The functions that do so are the triangular norms and conorms.

Definition 2.3 (t-norm and t-conorm). A t-norm T:[0,1]2→[0,1] is commutative, associative, monotone and has the unit element one: T(a,1)=a. A t-conorm S has the same properties with the unit element zero: S(a,0)=a.

The intersection of two fuzzy sets is μA∩B(x)=T(μA(x),μB(x)), the union μA∪B(x)=S(μA(x),μB(x)), and the complement μĀ(x)=1−μA(x). For degrees 0 and 1 all t-norms reduce to the logical and and all t-conorms to the logical or: this is what makes fuzzy logic an extension of classical logic. The two t-norms used in practice are the minimum and the algebraic product (table [2.2]).

Table 2.2. The common t-norms and t-conorms.

|  | t-norm (and) | t-conorm (or) |
|---|---|---|
| minimum / maximum | min ⁡(a,b) | max ⁡(a,b) |
| product / probabilistic sum | ab | a+b−ab |

As a small example, let the water be cold to degree 0.6 and the flow weak to degree 0.5. The statement “the water is cold and the flow is weak” then holds to degree min ⁡(0.6,0.5)=0.5 with the minimum and 0.6⋅0.5=0.3 with the product; “cold or weak” holds to degree max ⁡(0.6,0.5)=0.6 or 0.6+0.5−0.3=0.8. The minimum is the largest t-norm and has a simple logical reading (a chain is as strong as its weakest link); it is used in linguistic (Mamdani) controllers. The product is smooth, which matters for models: a model with product t-norm and differentiable membership functions is differentiable, and its derivatives, needed for linearization and gradient-based learning, exist everywhere. All Takagi–Sugeno models of this book use the product.

### 2.5 Fuzzy rules and rule bases

Knowledge is represented in fuzzy systems by if–then rules. A rule has two parts (fig. [2.4]):

- the antecedent (premise, if-part), a condition on the input variables, built from atomic propositions “xj is Ai,j” combined with and;
- the consequent (conclusion, then-part), the statement about the output that holds to the degree the antecedent holds.

The degree to which the antecedent of rule i holds for an input x is its degree of fulfillment wi(x), the t-norm of the memberships in its conditions. The three kinds of consequent define the three kinds of fuzzy systems of this book.

![Figure 2.4](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web14x.svg)

Figure 2.4. The anatomy of a fuzzy rule and the three kinds of consequent. The antecedent defines where the rule is valid, the consequent what holds there.

A rule base is a set of rules R1,…,Rc. Two ways of organizing it are common (fig. [2.5]).

- In a grid (table) rule base every input is partitioned separately and there is one rule for every combination of terms. With n inputs and p terms each, there are pn rules. The rule base is complete (every point of the input space is covered) and easy to read as a table, but its size grows exponentially with the number of inputs.
- In a scattered rule base each rule has its own fuzzy region, typically a cluster of data in the space of inputs and output. The number of rules is chosen freely, and regions are placed where the data and the nonlinearity are (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)).

![Figure 2.5](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web15x.svg)

Figure 2.5. Grid and scattered rule bases. (a) A grid of three terms per input gives nine rules, best written as a table; this is the rule table of the shower of example [2.2]. (b) A scattered rule base has one fuzzy region per rule, usually found by clustering.

Rules in fuzzymbc. A Rule has an antecedent, a consequent and a weight. The antecedent is a dictionary from variable names to term labels; a variable not listed does not constrain the rule. The consequent is one of three classes, one for each kind of rule (table [2.3]). An affine consequent names its variables explicitly, so the consequent variables need not be those of the antecedent: a dynamic model has a few variables in the antecedents and all regressors in the consequents (Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003)). A RuleBase is an ordered list of rules; RuleBase.grid(terms, consequent) creates a complete rule table from the term lists of the inputs and a function that returns the consequent of each combination, print(rule_base) lists the rules in words, and rule_base.table() returns them as a table.

Table 2.3. Consequent classes and the models they define.

| consequent | then-part | model type |
|---|---|---|
| Term("PS") | yis PS (a term of the output variable) | Mamdani |
| Constant(2.5) | y=2.5 | zero-order Takagi–Sugeno |
| Affine({"x1": 0.4, "x2": -1}, 3.0) | y=0.4x1−x2+3 | first-order Takagi–Sugeno |

### 2.6 Mamdani inference

In a Mamdani (linguistic) fuzzy system [[6](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@mamdani:1975)] both the antecedents and the consequents are fuzzy sets, as in the rule “if the water is cold and the flow is weak then open the hot tap much”. The system is the direct formalization of expert knowledge in words. To compute a crisp output from crisp inputs, it goes through four steps (fig. [2.6]).

![Figure 2.6](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web16x.svg)

Figure 2.6. The steps of Mamdani inference. The result of step 3 is a fuzzy set of the output, which step 4 reduces to a number.

1.
Fuzzification: the membership of every input in every term that appears in the rules, μAi,j(xj).

2.
Degree of fulfillment of each rule, combining its conditions with a t-norm:

| wi(x)=min⁡(μAi,1(x1),…⁡,μAi,n(xn))orwi(x)=∏j=1nμAi,j(xj). | (2.1) |
|---|---|

3.
Implication and aggregation: the consequent set Bi of each rule is limited to the degree of fulfillment, by clipping (minimum implication, min ⁡(wi,μBi(y))) or by scaling (wiμBi(y)), and the limited sets are combined into one output set, usually by the maximum:

| μB′(y)=max⁡i=1,…⁡,cmin⁡(wi(x),μBi(y)). | (2.2) |
|---|---|

4.
Defuzzification: a crisp value represents the output set B′. The centroid (center of gravity) is the most common,

| y=∫ yμB′(y)dy∫ μB′(y)dy; | (2.3) |
|---|---|

alternatives are the bisector of the area, the mean, smallest or largest of the maxima, and the height method, the mean of the peaks bi of the consequent sets weighted by the degrees of fulfillment, y=∑ ⁡iwibi∕∑iwi.

In fuzzymbc these choices are the settings of an Inference object (table [2.4]), and a FuzzySystem combines the input variables, the rule base, the output variable and the inference.

Table 2.4. Settings of the inference (Inference).

| setting | options | used by |
|---|---|---|
| and_ | "prod", "min" | all systems |
| implication | "min" (clipping), "prod" (scaling) | Mamdani |
| aggregation | "max", "sum" | Mamdani |
| defuzzification | "centroid", "bisector", "mom", "som", "lom", "height" | Mamdani |
| resolution | number of points of the output universe | Mamdani |



Example 2.2: Adjusting a shower

Everybody has adjusted a shower, and the knowledge used is linguistic. Two inputs are observed, the water temperature T (cold, good, hot, with typical values 30, 38 and 46∘C) and the flow F (weak, good, strong, with typical values 4, 10 and 16 l/min), and one output is decided, the change of the opening of the hot tap, ΔH, with five terms from NB (close much) through NS, ZE, PS to PB (open much), centered at −10, −5, 0, 5 and 10%. Nine rules, the table of fig. [2.5]a, express the strategy: cold water calls for more hot water, hot water for less, and a weak flow is also corrected by opening the hot tap. The system in code:

```
temp = LinguisticVariable.ruspini(
    "T", [30, 38, 46], labels=["cold", "good", "hot"], unit="°C"
)
flow = LinguisticVariable.ruspini(
    "F", [4, 10, 16], labels=["weak", "good", "strong"], unit="l/min"
)
tap = LinguisticVariable(
    "dH",
    [
        Triangular(-15, -10, -5, label="NB"),
        Triangular(-10, -5, 0, label="NS"),
        Triangular(-5, 0, 5, label="ZE"),
        Triangular(0, 5, 10, label="PS"),
        Triangular(5, 10, 15, label="PB"),
    ],
    universe=(-15, 15),
    unit="%",
)
table = {
    "cold": {
        "weak": "PB",
        "good": "PS",
        "strong": "PS",
    },  # rule table: rows T, columns F
    "good": {"weak": "PS", "good": "ZE", "strong": "NS"},
    "hot": {"weak": "NS", "good": "NS", "strong": "NB"},
}
rules = RuleBase.grid(
    {"T": temp.labels, "F": flow.labels},
    lambda t: Term(table[t["T"]][t["F"]]),
)
shower = FuzzySystem(
    [temp, flow],
    rules,
    output=tap,
    inference=Inference(
        and_="min",
        implication="min",
        aggregation="max",
        defuzzification="centroid",
    ),
)
print(shower)  # the nine rules in words
x0 = np.array([33.0, 6.0])  # 33 °C, 6 l/min
print("change of the hot tap:", shower.predict([x0])[0], "%")

```

For T=33∘C and F=6 l/min the temperature is cold to degree 0.63 and good to degree 0.38, the flow weak to degree 0.67 and good to degree 0.33. Four rules fire (fig. [2.7]): “cold and weak” to degree min ⁡(0.63,0.67)=0.63, recommending PB; “cold and good” and “good and weak” recommending PS; and “good and good” recommending ZE. Each recommended set is clipped at the degree of fulfillment of its rule, the clipped sets are united, and the centroid of the union gives the decision: open the hot tap by 5.950%. The decision is a compromise between the active rules, weighted by how well each rule matches the situation.

!

Figure 2.7. Mamdani inference step by step for the shower atT=33∘C,F=6 l/min. Each row is an active rule: the memberships of the two inputs (left), the degree of fulfillment as the minimum of the two, and the clipped consequent set (right). The union of the clipped sets is defuzzified by its centroid (bottom right).

Repeating the computation on a grid of inputs gives the decision surface (fig. [2.8]): the rule base defines a nonlinear static map ΔH=f(T,F). With centroid defuzzification the surface is continuous but not smooth; mean-of-maximum defuzzification produces plateaus and jumps. A linguistic rule base is thus just a particular nonlinear function, which can be analyzed like any other. When such a system acts directly on a process, it is a fuzzy controller; Chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010) shows a fuzzy PI-type controller built in the same way and compares it with model-based control.

![Figure 2.8](https://complexsystemsintelligence.github.io/fuzzymbc/book/figures/00_fuzzy_systems/plot_02_mamdani_shower_2.png)

Figure 2.8. Decision surfaces of the shower rule base with two defuzzification methods. The rule table is the same; the defuzzification decides whether the map is continuous.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/fuzzymbc/blob/gh-pages/notebooks/auto_examples/00_fuzzy_systems/plot_02_mamdani_shower.ipynb)[Example `plot_02_mamdani_shower.py` in the gallery](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/00_fuzzy_systems/plot_02_mamdani_shower.html)

### 2.7 Takagi–Sugeno models

The rules of a Takagi–Sugeno (TS) model [[7](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@takagi:1985)] have fuzzy antecedents and functional consequents: the conclusion of a rule is not a word but a formula. In a first-order TS model every consequent is an affine function of the inputs:

| Ri:if z1is Ai,1and …and znzis Ai,nzthen yi=aiTx+bi,i=1,…,c. | (2.4) |
|---|---|

Two vectors appear in the rule. The variables in the antecedent, z=[z1,…,znz]T, describe where the process operates and thus which rule applies; in dynamic models they are called the scheduling variables (Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003)). The variables in the consequent, x=[x1,…,xn]T, are those the local model depends on. Often z=x, but z may be a few of the components of x, or even other variables.

The output of the model is the weighted mean of the rule outputs,

| ŷ=∑i=1cwi(z)yi∑i=1cwi(z)=∑i=1cβi(z)(aiTx+bi),βi(z)=wi(z)∑l=1cwl(z), | (2.5) |
|---|---|

where wi is the degree of fulfillment ([2.1]) with the product t-norm and βi the normalized degree of fulfillment; the βi are nonnegative and sum to one. The TS model replaces steps 3 and 4 of Mamdani inference by a weighted average (fig. [2.9]); it needs no output fuzzy set and no defuzzification.

![Figure 2.9](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web17x.svg)

Figure 2.9. The structure of a Takagi–Sugeno model. The antecedents compute from the scheduling variableszhow much each rule applies; the local models compute their outputs fromx; the model output is the weighted mean.

Zero-order (singleton) models. If the consequents are constants, yi=bi, the model is a zero-order TS model. It is identical to a Mamdani model whose consequent sets are singletons (or are represented by their peaks) and which uses product inference and height defuzzification. Zero-order models are simple and easy to interpret; first-order models need far fewer rules for the same accuracy, because each rule carries a slope as well as a level.

Matrix form. Collecting the parameters of rule i into 𝜃i=[aiTbi]T and extending the input with a one, xe=[xT1]T, the model output is

| ŷ=∑i=1cβi(z)xeT𝜃i=[β1xeTβ2xeT⋯βcxeT][𝜃1⋮]. | (2.6) |
|---|---|

For fixed antecedents the output is linear in the consequent parameters. This is the property that makes the identification of TS models a least-squares problem and allows prior knowledge to be added as linear constraints (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)). A multi-output model has one consequent per output in every rule, yi=Aix+bi; the antecedents and the weights βi are shared.

The fuzzy system in fuzzymbc. A FuzzySystem with Affine or Constant consequents is a Takagi–Sugeno system; its kind ("mamdani", "ts0" or "ts1") follows from the consequents. Figure [2.10] shows how it evaluates an input, and table [2.5] lists its methods. Every intermediate result of the inference is available, which is what the figures of this chapter use.

![Figure 2.10](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web18x.svg)

Figure 2.10. How a FuzzySystem evaluates its input. A Takagi–Sugeno system combines the normalized degrees of fulfillment with the local model outputs; a Mamdani system builds and defuzzifies an output set.

Table 2.5. Methods of FuzzySystem.

| method | result |
|---|---|
| predict(X) (or fs(X)) | crisp outputs for the rows of X |
| memberships(X), degrees(X), firing_strengths(X) | the inference steps 1 and 2: memberships, degrees of fulfillmentwi, normalizedβi |
| local_outputs(X) | TS: outputs of the rule consequentsyi |
| rule_outputs(x), output_set(x) | Mamdani: implied sets of the rules and their aggregation |
| jacobian(X, method) | derivative of the output, "taylor" or "lpv" (Section [2.9]) |
| linearize(x0, method) | slope and offset of the affine approximation at x0 |
| invert(target, x, index) | the value of input index that gives the output target |
| local_models() | TS: coefficients and offsets of the rules |
| rule_table(), print(fs) | the rule base as a table or in words |
|  |



Example 2.3: A water heater model written by an engineer

The outlet temperature T of a water heater rises with the heating power Q, and more steeply at low flow F, because the water stays longer in the heater. An engineer expresses this with three rules, with the flow as the scheduling variable and the power in the consequents:

- if F is low then T=15+0.040Q;
- if F is medium then T=15+0.025Q;
- if F is high then T=15+0.015Q.

The terms low, medium and high form a Ruspini partition with peaks 40, 70 and 100 l/h. The model is built term by term, exactly as written:

```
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

```

print(heater) returns the three rules in words. Calling the model answers the questions a controller asks: what is the temperature at an operating point, how strongly does it react to the power there, and which power gives a desired temperature? At F=55 l/h the flow is low to degree 0.5 and medium to degree 0.5, so the two first rules are blended with equal weights:

| T=0.5(15+0.040⋅800)+0.5(15+0.025⋅800)=41.00∘Cat Q=800W. |
|---|

The code computes the same, together with the local gain 0.03250 K/W and the power that gives 40∘C, 769.2 W (fig. [2.11]):

```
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

```

!

Figure 2.11. The water heater model written by hand. (a) The terms of the scheduling variable, the flow. (b) The model output against the flow for three heating powers, and the inverse: the power that gives40∘C at 55 l/h.



Example 2.4: Crisp and fuzzy rules

The difference between sharp and fuzzy antecedents is best seen on one input. Three rules with affine consequents, ifzis small then y=0.1z+6.4, ifzis medium then y=−0.5z+4, ifzis large then y=z−2, are evaluated twice: with crisp, non-overlapping antecedent sets and with overlapping triangular sets (fig. [2.12]; first edition, Example 2.1). With crisp sets exactly one rule fires at every point, and the model jumps from one line to the next. With fuzzy sets neighboring rules fire together, and the lines are blended into a smooth nonlinear function. The consequents are the same; only the antecedents decide whether the model is a switching collection of lines or one smooth model.

!

Figure 2.12. The same three rules with crisp antecedents (a, b) and with overlapping fuzzy antecedents (c, d). Crisp rules give a discontinuous piecewise affine map, fuzzy rules a smooth interpolation of the three local models (thin lines).



Example 2.5: Two inputs: a rule table and its weights

With two inputs and a grid of fuzzy sets on each, the rules form a table, and the normalized degrees of fulfillment of the rules tile the input plane: each is a “hill” over the region of its rule, and the hills sum to one everywhere when the partitions of the inputs are Ruspini partitions and the product is used for the conjunction. Figure [2.13] shows the nine hills of a 3×3 grid and the output of a TS model whose consequents were estimated by least squares from data of a smooth function (first edition, Example 2.2).

!

Figure 2.13. A3×3grid of triangular sets on two inputs: (a) the nine normalized degrees of fulfillment, which sum to one at every point; (b) the output of the Takagi–Sugeno model identified from data.

### 2.8 Interpolation of local models

Equation ([2.5]) has a simple geometric meaning: the TS model interpolates between its local models, and the antecedent membership functions decide how. Consider one input partitioned by a Ruspini partition of triangles with peaks v1<v2<⋯<vc. Between two neighboring peaks only two rules are active, with βi=(vi+1−z)∕(vi+1−vi) and βi+1=1−βi, so

| ŷ=βiyi+(1−βi)yi+1,vi≤z≤vi+1. | (2.7) |
|---|---|

A zero-order model with a Ruspini partition is therefore piecewise linear interpolation between the points (vi,bi): the rules are the support points of a lookup table. A first-order model interpolates between lines. With Gaussian sets every rule contributes everywhere, and the blending is smooth. 

Example 2.6: Five rules for one curve

The function y= sin ⁡x+0.1x2 on [−3,3] is described by five rules with peaks at −3,−1.5,0,1.5,3. In the zero-order model each rule states the value of the function at its peak; in the first-order model each rule states the tangent of the function at its peak:

```
peaks = np.linspace(-3, 3, 5)
xvar = LinguisticVariable.ruspini(
    "x", peaks, labels=["NB", "NS", "ZE", "PS", "PB"]
)
rule_terms = [{"x": lab} for lab in xvar.labels]
# first order: tangents of f at the peaks
# zero order: values of f at the peaks
df = np.cos(peaks) + 0.2 * peaks
theta1 = np.column_stack([df, f(peaks) - df * peaks])
ts1 = FuzzySystem.takagi_sugeno([xvar], rule_terms, theta1)
ts0 = FuzzySystem.takagi_sugeno([xvar], rule_terms, f(peaks)[:, None])
print(ts1)

```

Figure [2.14] shows the result. The zero-order model connects the five points by straight lines. The first-order model blends the tangents, and here a less obvious fact appears: although its local models are the exact tangents of the function at the peaks, between the peaks the interpolated model bulges away from the function, because blending two tangents is not the same as following the curve. The tangent-based model has an error of 0.1374, hardly better than the zero-order model through the five points (0.1485). A first-order model whose consequents are fitted to data with the same five rules reaches 8.954×10−3, against 0.07214 for a fitted zero-order model (fig. [2.15]). Accuracy and the local meaning of the rules are thus two different goals; the next section makes this precise.

!

Figure 2.14. Takagi–Sugeno models as interpolation of local models. Top: the normalized degrees of fulfillment of five rules for a Ruspini partition (a) and a Gaussian partition (b). Bottom: the local models (dashed, the tangents of the function at the rule peaks), the first-order model output (black) and, in (c), the zero-order model through the five points.

!

Figure 2.15. Accuracy versus the number of rules for zero-order and first-order TS models identified by least squares (Ruspini partitions). Affine consequents need far fewer rules for the same error.

### 2.9 Local and global interpretation

What does a single rule of a TS model mean? Two answers are possible [[10](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:localglobal), [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@abonyi:2000:intcom), [12](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@johansen:2000)].

- In the local interpretation each rule is a local model of the system: in the region where its antecedent is fulfilled, yi=aiTx+bi approximates the system itself, and ai is close to the local gain (the Jacobian) of the system there. The model is a collection of linearizations, glued together by the membership functions.
- In the global interpretation only the model output ([2.5]) has a meaning. The rules are basis functions of a function approximator; their parameters can be anything, as long as the weighted mean fits the data. A rule may have the wrong slope, even the wrong sign, and still contribute to a good overall fit.

Which interpretation is valid depends on how the consequents were estimated (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)). Global least squares minimizes the error of the model output; it yields the best fit but gives no guarantee about the individual rules. Local least squares fits every rule to the data of its own region, weighted by its degree of fulfillment; it yields local models that approximate the local linearizations, at the price of a larger output error.

The difference matters because control uses the model’s gains. Two ways of obtaining the gain of a TS model at a point x0 correspond to the two interpretations (here with z=x). Differentiating ([2.5]) gives

| ∂ŷ∂xj\|x0=∑i=1cβi(x0)ai,j⏟interpolated local gains+∑i=1cyi(x0)∂βi∂xj\|x0⏟effect of moving between rules. | (2.8) |
|---|---|

The first term is the gain of the local models, interpolated with the current weights; it is all that remains if the second term is neglected, and it is called the LPV (linear parameter-varying) or local linearization. The second term arises because the weights βi change with x; it is small when the local models agree with each other where they overlap, that is, when they are good local linearizations. The full derivative is the Taylor linearization. 

Example 2.7: Local and global estimation of the same rules

Seven overlapping Gaussian rules are fitted to noisy samples of y= sin ⁡x+0.1x2, once by local and once by global least squares; the slopes of the rules are compared with the true tangents at the rule centers:

```
centers = np.linspace(-3, 3, 7)
ant = RuleAntecedent(
    [LinguisticVariable.gaussian("x", centers, 0.6)]
)  # overlapping rules
models = {
    est: TSModel(antecedent=ant, estimation=est).fit(X, y)
    for est in ("local", "global")
}
for est, m in models.items():
    rmse = np.sqrt(np.mean((m.predict(grid) - f(grid[:, 0])) ** 2))
    slope_err = np.sqrt(
        np.mean((m.coef_[1:-1, 0, 0] - df(centers[1:-1])) ** 2)
    )  # inner rules
    print(f"{est:6s} output RMSE {rmse:.4f}, slope error {slope_err:.3f}")

```

The globally estimated model fits the function almost perfectly (error 5.245×10−3), but its local lines bear little resemblance to the tangents (slope error 0.6064, fig. [2.16]b); the locally estimated model fits worse (0.05799), but its local models are close to the tangents (0.1394, panel a). The lower panels show the consequence for the gains. For the globally estimated model only the Taylor derivative is right (error 0.03441 against 0.6143 for the LPV derivative); for the locally estimated model both are reasonable.

!

Figure 2.16. Local and global estimation of the consequents of a TS model with seven overlapping Gaussian rules. Top: local models (solid) and the true tangents at the rule centers (dotted). Bottom: the derivative of the model computed in two ways, by Taylor expansion of the whole model and by interpolating the slopes of the local models (LPV), against the true derivative.

The rule for practice is simple: the local (LPV) reading of a model is allowed only if the model was identified to be read locally. fuzzymbc records the estimation method in the attribute interpretation_ of every model, and the controllers use it to choose the linearization.

### 2.10 Linearization

To linearize a model at an operating point x0 means to replace it, near x0, by an affine function:

| ŷ(x)≈gTx+d. | (2.9) |
|---|---|

Linearization is the bridge between fuzzy models and linear control: a predictive controller linearizes the model at every sample (Chapter [11](https://complexsystemsintelligence.github.io/fuzzymbc/book/11-model-predictive-control-with-fuzzy.html#x17-21300011)), and the stability of a dynamic model is judged from its linearizations (Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003)). The two readings of the previous section give two linearizations (fig. [2.17]):

- Taylor: g=∇ ⁡ŷ(x0) from ([2.8]) and d=ŷ(x0)−gTx0: the tangent of the model at x0. Exact for small deviations, valid for every identification method.
- LPV: g=∑ ⁡iβi(x0)ai and d=∑ ⁡iβi(x0)bi: the local models frozen with the weights at x0. It coincides with the model output at x0, but its slope is the interpolated slope of the rules; meaningful only under the local interpretation.

![Figure 2.17](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web19x.svg)

Figure 2.17. Taylor and LPV linearization of a two-rule TS model atx0=3.2. The Taylor linearization is the tangent of the model curve (slope 1.04); the LPV linearization blends the slopes of the two rules, 0.35 and 0.9, with the weights atx0(here 0.5 each, slope 0.625) and ignores how the weights change. They agree when the rules are good local models.



Example 2.8: Two linearizations of one model

The two-rule model of fig. [2.17] has the local models y1=0.35x+0.4 and y2=0.9x−0.6 and sigmoid-shaped weights that cross at x0=3.2, where β1=β2=0.5. The LPV linearization at x0 blends the slopes: g=0.5⋅0.35+0.5⋅0.9=0.625. The Taylor linearization adds the second term of ([2.8]): the weights move from rule 1 to rule 2 as x grows, and at x0 rule 2 lies above rule 1 (y2(3.2)=2.28, y1(3.2)=1.52). Moving to the right therefore shifts weight to the higher rule and raises the output by an extra (y2−y1)∂β2∕∂x=0.76⋅0.55=0.42 per unit of x, where ∂β2∕∂x=2.2β1β2=0.55 is the slope of the sigmoid weight. The tangent slope is 0.625+0.42=1.04. The two linearizations differ by two thirds, because the two rules disagree strongly where they overlap: these rules are not good local models of the curve at x0. In fuzzymbc both are one call, fs.linearize([3.2], method="taylor") and method="lpv", each returning the slope and the offset; fs.jacobian(X, method) evaluates the slopes on many points at once.

Derivatives of grid models. For triangular Ruspini partitions the memberships are piecewise linear, so a zero-order model is piecewise linear and its derivative piecewise constant, with jumps at the peaks of the sets. A first-order model has a continuous output but its Taylor derivative still jumps where the slopes of the memberships change, while the LPV derivative, the blend of the local slopes, is continuous (fig. [2.18]; first edition, Example 2.4). For control this means: the derivative of a grid model is only as smooth as its membership functions; Gaussian or B-spline sets give smooth derivatives.

![Figure 2.18](https://complexsystemsintelligence.github.io/fuzzymbc/book/figures/01_structures/plot_04_derivatives_1.png)

Figure 2.18. A sine approximated by zero-order and first-order grid models with triangular Ruspini sets (top) and their derivatives (bottom): piecewise constant for the zero-order model, Taylor and LPV derivatives for the first-order one.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/fuzzymbc/blob/gh-pages/notebooks/auto_examples/01_structures/plot_04_derivatives.ipynb)[Example `plot_04_derivatives.py` in the gallery](https://complexsystemsintelligence.github.io/fuzzymbc/auto_examples/01_structures/plot_04_derivatives.html)

### 2.11 Inversion

A model y=f(x) answers the question what output does this input give? A controller asks the opposite question: which input gives the desired output? The answer is the inverse function. If f is continuous and strictly monotone on an interval [xmin ⁡,xmax ⁡], then for every target y∗ between f(xmin ⁡) and f(xmax ⁡) there is exactly one input with f(x∗)=y∗, and

| x∗=f−1(y∗). | (2.10) |
|---|---|

Geometrically, f−1 reads the graph of f backwards: from the target on the output axis horizontally to the curve and down to the input axis.

A model usually has several inputs, ŷ=f(x1,xr), of which only one, x1, is manipulated by the controller; the others, xr, are given at the moment of the decision (measured disturbances, past outputs and inputs). The inverse is then taken with respect to x1 at the current values of the others:

| x1∗=f−1(y∗;xr)such thatf(x1∗,xr)=y∗. | (2.11) |
|---|---|

It exists and is unique where the sectionx1↦f(x1,xr) is strictly monotone. For a TS model with a Ruspini grid partition and zero-order consequents the section is monotone in x1 if, for every combination of the other terms, the consequents increase (or decrease) along the terms of x1; then the inverse is again a piecewise linear interpolation and can be written in closed form. For general models fuzzymbc solves ([2.11]) numerically: it brackets the solution on a grid of x1 values and refines it with Brent’s method. When several solutions exist, the one closest to a preferred value is chosen, in control the current input, which avoids jumps between branches. When y∗ is out of reach, the input that comes closest is returned and the caller is told. 

Example 2.9: Inverting a fuzzy model

One input. Three rules on a Ruspini partition with peaks 0, 2 and 4, “if x is low then y=0.3x+1”, “if x is medium then y=1.5x−0.4”, “if x is high then y=0.4x+4”, define a monotone curve. The input that gives the target y∗=3 is

```
x = LinguisticVariable.ruspini(
    "x", [0, 2, 4], labels=["low", "medium", "high"]
)
# rules: IF x is low THEN y = 0.3x + 1
#        IF x is medium THEN y = 1.5x - 0.4
#        IF x is high THEN y = 0.4x + 4
f = FuzzySystem.takagi_sugeno(
    [x],
    [{"x": "low"}, {"x": "medium"}, {"x": "high"}],
    np.array([[0.3, 1.0], [1.5, -0.4], [0.4, 4.0]]),
)
y_target = 3.0
x_star, ok = f.invert(y_target, [1.0], index=0)  # x* = f^{-1}(y*)
print(
    f"x* = f^-1({y_target}) = {x_star:.3f}; "
    f"check: f(x*) = {f.predict([[x_star]])[0]:.3f}"
)

```

x∗=f−1(3)=2.159, and evaluating the model there returns 3 again (fig. [2.19]a).

Two inputs. A zero-order model of x1 and x2 has eight rules; for small x2 its output increases with x1, for large x2 it rises and falls again. The inverse with respect to the manipulated input x1 is computed for three values of x2, preferring solutions close to the current input x1=1:

```
x1 = LinguisticVariable.ruspini(
    "x1", [0, 1, 2, 3], labels=["very low", "low", "high", "very high"]
)
x2 = LinguisticVariable.ruspini("x2", [0, 2], labels=["small", "large"])
terms = [{"x1": a, "x2": b} for a in x1.labels for b in x2.labels]
# zero-order rules: increasing in x1 for small x2, with a maximum for large x2
theta = np.array([[0.0], [0.0], [1.0], [2.5], [2.0], [3.2], [3.0], [1.0]])
model = FuzzySystem.takagi_sugeno([x1, x2], terms, theta)
target = 1.6
solutions = {}
for z in (0.0, 1.0, 2.0):
    value, ok = model.invert(
        target, [1.0, z], index=0, prefer=1.0
    )  # x1* = f^{-1}(y*; x2)
    solutions[z] = value
    print(f"x2 = {z}: x1* = {value:.3f} (reached: {ok})")

```

For x2=0 and x2=1 the sections are monotone and the inverse is unique, x1∗=1.600 and 0.9143. For x2=2 two inputs give the target, and the one closest to the current input, x1∗=0.6400, is returned (fig. [2.19]b).

!

Figure 2.19. Inversion of fuzzy models. (a) One input: the inverse reads the curve backwards,x∗=f−1(y∗). (b) Two inputs: sections of the model for three values ofx2; open circles mark all solutions of f(x1,x2)=y∗, filled circles the inverse closest to the current input.

Monotonicity is a property the identification must deliver: a model fitted to noisy data can be non-monotone where the process is monotone, and its inverse then jumps. Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004) shows how to enforce monotonicity by linear constraints on the consequents, and Chapter [10](https://complexsystemsintelligence.github.io/fuzzymbc/book/10-inverse-model-and-internal-model.html#x16-20000010) uses the inverse as a controller.

### 2.12 Multivariate membership functions

Grid partitions treat each input separately; their regions are rectangles aligned with the axes. When the nonlinearity follows a direction that is not aligned with the axes, or when data fill only part of the input space, multivariate membership functions are more economical. A particularly useful construction divides the input space into simplices (triangles in two dimensions) by a Delaunay triangulation of a set of nodes and defines the membership of each node as its barycentric coordinate (fig. [2.20]). Each node is a rule, and a point is described by the nodes of the simplex that contains it. The memberships form a partition of unity, and the model is piecewise linear interpolation between values at the nodes, the multivariate analogue of the zero-order Ruspini model.

![Figure 2.20](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web20x.svg)

Figure 2.20. Multivariate membership functions on a Delaunay triangulation. Each node is a rule; a point is described by the three nodes of the triangle that contains it.



Example 2.10: A pyramid-shaped membership function

Five nodes, the corners of the unit square and its center, are triangulated into four triangles. The membership function of the center node is one at the center, zero at the corners and linear on each triangle: a pyramid (fig. [2.21]a; first edition, Example 2.3). A point x in one of the triangles belongs to its three vertices with degrees equal to its barycentric coordinates, which sum to one (panel b). A model with these memberships and a value at every node is a piecewise linear surface through the five node values. Chapter [6](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1500006) develops such models and their identification under prior knowledge.

!

Figure 2.21. (a) The multivariate membership function of the center node of five nodes: a pyramid over the triangles that share the node. (b) The Delaunay partition and the memberships of a pointxin the three nodes of its triangle.

### 2.13 Accuracy and interpretability

Fuzzy systems with Gaussian membership functions, product inference and singleton or affine consequents are universal approximators: for every continuous function on a bounded domain and every tolerance there is a fuzzy system that approximates the function within the tolerance [[8](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@wang:1992)]. The proof uses the fact that the normalized degrees of fulfillment are a family of basis functions; a zero-order TS model is formally a normalized radial basis function network, and a first-order TS model a local model network [[13](https://complexsystemsintelligence.github.io/fuzzymbc/book/bibliography.html#cite.0@nelles:2020)].

Universal approximation, however, says nothing about how many rules are needed, and it says nothing about whether the rules still mean something. A model for control has both requirements: it must be accurate, and its rules should remain readable local models, because the controller uses their gains and the engineer checks them. The two requirements pull in different directions, and the estimation method decides which one wins. 

Example 2.11: How many rules?

First-order TS models with 3 to 15 Gaussian rules are fitted to noisy samples of y= sin ⁡x+0.1x2, once by global and once by local least squares; for each model the output error and the error of the rule slopes against the true tangents are recorded:

```
results = {"local": , "global": }
counts = [3, 5, 7, 9, 11, 15]
for c in counts:
    centers = np.linspace(-3, 3, c)
    sigma = 0.6 * (centers[1] - centers[0])  # overlap grows with c
    ant = RuleAntecedent([LinguisticVariable.gaussian("x", centers, sigma)])
    for est in ("local", "global"):
        m = TSModel(antecedent=ant, estimation=est).fit(X, y)
        rmse = np.sqrt(np.mean((m.predict(grid) - f(grid[:, 0])) ** 2))
        slope = np.sqrt(
            np.mean((m.coef_[1:-1, 0, 0] - df(centers[1:-1])) ** 2)
        )
        results[est].append((rmse, slope))
        print(
            f"{c:2d} rules, {est:6s}: output RMSE {rmse:.4f}, "
            f"slope error {slope:.3f}"
        )

```

The globally estimated model is accurate already with three wide rules (output error 4.466×10−3), but the slopes of its rules drift away from the tangents as rules are added: the slope error grows from 0.2949 with three rules to 1.771 with fifteen, because neighboring rules compensate each other (fig. [2.22]c). The locally estimated model needs more rules for the same accuracy (0.3905 with three rules, 4.786×10−3 with fifteen), but with every added rule its local models come closer to the tangents (slope error 0.02946 with fifteen rules). With enough rules, local estimation gives a model that is both accurate and readable; global estimation with many rules gives an accurate model whose rules mean nothing.

!

Figure 2.22. Accuracy and interpretability. (a) Output error and (b) error of the rule slopes against the number of rules for global and local estimation. (c) Fifteen globally estimated rules: an accurate model whose local lines contradict the curve.

The number of rules also has a structural limit. With a grid partition it grows as pn; with n=4 variables in the antecedents and five terms each there are 625 rules, far more than data can determine. Three remedies run through the book: keep the antecedent (scheduling) vector z short and put the other variables only in the affine consequents (Chapter [3](https://complexsystemsintelligence.github.io/fuzzymbc/book/03-dynamic-models-from-linear-to.html#x7-650003)), place rules where the data are by clustering (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)), and select the relevant variables and rules by orthogonal least squares (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)).

### 2.14 Identified models in the same representation

The models of this chapter were written by hand. In practice most fuzzy models are identified from data, and the estimators of fuzzymbc return them in the same representation, so that an identified model can be printed, read, edited and evaluated like a model written by an engineer. Figure [2.23] shows how the package is organized around this shared core.

![Figure 2.23](https://complexsystemsintelligence.github.io/fuzzymbc/book/main_web21x.svg)

Figure 2.23. The layers of the fuzzymbc package. The fuzzy-system core at the bottom is shared by all models; the dynamic models present one interface to identification and control.

Three design decisions run through the package. (1) One representation for fuzzy systems: a fuzzy model is a FuzzySystem, whether written by hand or identified. (2) One interface for dynamic models: every dynamic model answers the same questions (one-step prediction, simulation, multi-step forecast, local linear model, steady state), so any model can be plugged into any controller. (3) scikit-learn conventions: estimators are configured in the constructor, fitted with fit, and keep the fitted quantities in attributes ending with an underscore (theta_, system_).

TSModel is the central estimator; its main parameters (table [2.6]) say how the antecedents are found, which variables enter the antecedents and the consequents, and how the consequents are estimated. After fitting, model.system_ returns the identified model as a FuzzySystem: grid antecedents become linguistic variables with triangular terms, clustering antecedents become Gaussian terms, one per rule and variable, and the consequents become Constant or Affine objects. Conversely, TSModel.from_system(fs) turns a Takagi–Sugeno system into an estimator object, so a model written by an expert can be refined with data, constrained, or used in the dynamic models and controllers.

Table 2.6. Main parameters of TSModel.

| parameter | meaning |
|---|---|
| antecedent | None/"grid": Ruspini grid on the data range; "gk", "gg", "mgg": fuzzy clustering (Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)); or an antecedent object written by hand |
| n_sets, n_rules | terms per variable of a grid; number of clusters (rules) |
| antecedent_features | columns of X in the antecedents (the scheduling variablesz) |
| consequent_features | columns of X in the affine consequents (x) |
| order | 0 (constants) or 1 (affine consequents) |
| estimation | "local", "global" or "combined" least squares (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)) |
| constraints | prior knowledge as linear constraints on the consequents (Chapter [4](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)) |
| feature_names | names of the columns, used in the rules |
|  |



Example 2.12: Reading and editing an identified model

The steady-state characteristic of the pH reactor of the book (the titration curve, Appendix [A.1](https://complexsystemsintelligence.github.io/fuzzymbc/book/a-process-models-of-the-case.html#x22-272000A.1)) is identified with four rules by Gustafson–Kessel clustering, a method of Chapter [5](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005):

```
model = TSModel(
    antecedent="gk", n_rules=4, feature_names=["F"], random_state=0
).fit(X, y)
fs = model.to_system(
    output_name="pH"
)  # the identified model as a FuzzySystem
print(fs)  # rules with Gaussian terms and affine consequents
print(fs.inputs[0])  # the linguistic variable F and its terms
table = fs.rule_table()  # pandas DataFrame of the rule base

```

The printed rule base reads “if F is A1 then pH =0.0966F−39.9” and so on: four local lines, one of them steep in the neutralization region. Since the model is an ordinary FuzzySystem, a rule can be changed by hand, here the slope of the rule of the largest flows is tripled around its center:

```
rules = list(fs.rules)
i = int(
    np.argmax([fs.inputs[0][j].peak for j in range(fs.n_rules)])
)  # the rule of the largest flows
old = rules[i].consequent
c = fs.inputs[0][i].peak
rules[i] = Rule(
    rules[i].antecedent,
    Affine({"F": 3 * old.coef["F"]}, old.intercept - 2 * old.coef["F"] * c),
    rules[i].weight,
)  # triple the slope of that rule around its center
from fuzzymbc.fuzzy import FuzzySystem  # noqa: E402

edited = FuzzySystem(
    fs.inputs, rules, output="pH", interpretation=fs.interpretation
)

```

Figure [2.24] shows the normalized degrees of fulfillment of the four rules, the local lines and the two models.

!

Figure 2.24. An identified model read as a rule base. Top: the normalized degrees of fulfillment of the four rules found by clustering. Bottom: the titration data, the local models of the rules (dotted), the model output and the model after one rule was edited by hand.

The arrays of the package follow one convention: inputs are matrices with one row per sample and one column per variable, outputs of single-output models are vectors, and histories of dynamic models are ordered with the oldest sample first. Variables are referred to by name in rules and by column in estimators; feature_names connects the two. Data sets carry a flag measured, and figures made from simulated data are labeled.

In a nutshell: Fuzzy systems

- Fuzzy sets give words a gradual meaning; a linguistic variable is partitioned into terms, ideally a partition of unity.
- Rules combine fuzzy antecedents (where) with consequents (what). Mamdani rules have fuzzy consequents and need defuzzification; Takagi–Sugeno rules have constant or affine consequents and compute a weighted mean that is linear in the consequent parameters.
- A TS model interpolates local models; with a Ruspini partition and constants it is piecewise linear interpolation.
- Local (LPV) reading and Taylor linearization coincide only when the rules are good local models, which local estimation favors and global estimation does not guarantee.
- The inverse x∗=f−1(y∗) exists where the model is monotone in the manipulated input.
- In fuzzymbc: membership function classes, LinguisticVariable, Rule/RuleBase with Term, Constant, Affine; FuzzySystem evaluates, linearizes and inverts; identified models are FuzzySystems too.

### Questions

1.
Draw a Ruspini partition with peaks 0,1,3 and compute the memberships of x=2.

2.
In example [2.2], compute by hand the degrees of fulfillment of the four active rules with the product t-norm. Which rule gains most relative to the minimum?

3.
Why does a TS model with a Ruspini partition and constant consequents reproduce piecewise linear interpolation? What changes with Gaussian sets?

4.
In example [2.3], compute the temperature at F=85 l/h and Q=1000 W by hand, and the power that gives 40∘C there.

5.
A globally identified TS model has a rule with a negative slope in a region where the process gain is positive. Is the model wrong? When does it matter?

6.
Under which condition does a zero-order TS model with a Ruspini grid partition have a unique inverse in its first input?
