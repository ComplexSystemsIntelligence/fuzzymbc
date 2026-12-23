# Notation

> The same symbols are used in every chapter and, where possible, the same names in the code. Vectors are bold lower case, matrices bold upper case; T denotes the transpose.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/notation.html

## Notation



The same symbols are used in every chapter and, where possible, the same names in the code. Vectors are bold lower case, matrices bold upper case; T denotes the transpose.

#### Signals and time



|  |
|---|
| symbol | meaning | code |
|  |
|  |
|  |  |  |
| k, Ts | discrete time (sample index), sampling time | k, dt |
| u(k), u(k) | manipulated input; vector of m inputs | u |
| y(k), y(k) | controlled output; vector of q outputs | y |
| ŷ(k) | model output, prediction | predict |
| d(k) | measured or unmeasured disturbance | d |
| r(k), w(k) | reference (set point), reference trajectory of a predictive controller | r |
| e(k) | control error r−y; in identification the prediction error |  |
| q−1 | backward shift operator, q−1y(k)=y(k−1) |  |
| us, ys | steady state (operating point) | steady_state |
|  |
|  |
|  |
|  |

#### Dynamic models



|  |
|---|
| symbol | meaning | code |
|  |
|  |
|  |  |  |
| na, nb, nd | output order, input order, dead time in samples | na, nb, nk |
| φ(k) | regressor [y(k−1),…,y(k−na),u(k−nd),…,u(k−nd−nb+1)]T | make_regressors |
| aj, bj | ARX coefficients; A(q), B(q) their polynomials | ARXModel |
| Aj, Bj | coefficient matrices of a MIMO ARX model |  |
| G(q), h(k), S(k) | transfer function, impulse response, step response | step_response |
| K, T, p | static gain, time constant, pole | dcgain, poles |
| x(k); F, G, H | state; state-space matrices | to_ss |
| f(⋅), v(k) | static nonlinearity of a block-oriented model, intermediate signal |  |
|  |
|  |
|  |
|  |

#### Fuzzy models



|  |
|---|
| symbol | meaning | code |
|  |
|  |
|  |  |  |
| A, μA(x) | fuzzy set and its membership function | MembershipFunction |
| Ri, c | the i-th rule; number of rules | Rule, n_rules |
| z | scheduling vector: the variables of the antecedents | antecedent_features, scheduling |
| x | input vector of a static model; variables of the consequents | X |
| Ai,j | fuzzy set of variable j in rule i |  |
| wi(z) | degree of fulfillment of rule i | degrees |
| βi(z) | normalized degree of fulfillment, wi∕∑ ⁡lwl | firing_strengths |
| yi | output of the consequent of rule i | local_outputs |
| ai, bi | coefficients and offset of an affine consequent | Affine |
| 𝜃i, 𝜃 | consequent parameters of rule i; of all rules stacked | theta_ |
| vl | peak (core) of a fuzzy set; node of a Delaunay model | peak |
|  |
|  |
|  |
|  |

#### Identification and control



|  |
|---|
| symbol | meaning | code |
|  |
|  |
|  |  |  |
| N | number of data samples |  |
| Φ, Y | regressor matrix, target vector |  |
| G𝜃≤h, Ge𝜃=he | prior knowledge as linear constraints | LinearConstraints |
| Hp1, Hp, Hc | minimum and maximum prediction horizon, control horizon | hp1, hp2, hc |
| Δu(k) | input move u(k)−u(k−1) |  |
| λ, Q, Λ | move suppression; output and move weights | lam, Q |
| p, Θ | free response; dynamic matrix of the forced response | dynamic_matrix |
| J | cost function of a predictive controller |  |
| Ki | state-feedback gain of rule i (PDC) | pdc_gains |
| ISE, IAE | ∑ ⁡ke2(k), ∑ ⁡k\|e(k)\|: sample sums; where an example gives a time span, multiplied by Ts (integrals) | .ise, .iae |
|  |
|  |
|  |
|  |
