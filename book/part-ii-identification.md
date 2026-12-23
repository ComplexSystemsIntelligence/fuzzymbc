# II Identification

> Open-access second edition of Fuzzy Model Identification for Control with the fuzzymbc Python package: Takagi-Sugeno and MMF fuzzy models, identification with prior knowledge, block-oriented and MIMO models, inverse-model control, fuzzy and nonlinear MPC, multivariable MPC, adaptive control and PDC, with runnable Colab examples.

Source: https://complexsystemsintelligence.github.io/fuzzymbc/book/part-ii-identification.html

# Part II
Identification

4 [Identification: from least squares to prior knowledge](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1040004)
4.1 [The identification problem](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1050004.1)
4.2 [Linear regression and least squares](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1090004.2)
4.3 [The nonlinear identification problem](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1140004.3)
4.4 [Least squares for fuzzy models: global and local](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1150004.4)
4.5 [Recursive least squares](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1200004.5)
4.6 [Prior knowledge as linear constraints](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1210004.6)
4.7 [Constrained estimation by quadratic programming](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-1220004.7)
[Questions](https://complexsystemsintelligence.github.io/fuzzymbc/book/04-identification-from-least-squares-to.html#x9-125000)
5 [Antecedents: partitions, clusters and model structure](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1260005)
5.1 [What the antecedents decide](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1270005.1)
5.2 [Fuzzy clustering](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1300005.2)
5.3 [From clusters to rules](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1350005.3)
5.4 [Operating regimes and network interpretations](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1400005.4)
5.5 [The structure of the model](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-1430005.5)
[Questions](https://complexsystemsintelligence.github.io/fuzzymbc/book/05-antecedents-partitions-clusters-and-model.html#x10-149000)
6 [Fuzzy models with multivariate membership functions](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1500006)
6.1 [Simplicial partitions and multivariate membership functions](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1510006.1)
6.2 [Building the partition step by step](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1550006.2)
6.3 [Prior knowledge as constraints on the node values](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-1570006.3)
[Questions](https://complexsystemsintelligence.github.io/fuzzymbc/book/06-fuzzy-models-with-multivariate-membership.html#x11-160000)
7 [Identification of block-oriented fuzzy models](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1610007)
7.1 [Why separate statics and dynamics](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1620007.1)
7.2 [Identification of the hybrid fuzzy convolution model](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1650007.2)
7.3 [Identification of the fuzzy Hammerstein model](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-1680007.3)
[Questions](https://complexsystemsintelligence.github.io/fuzzymbc/book/07-identification-of-block-oriented-fuzzy.html#x12-173000)
8 [Identification of MIMO fuzzy models](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-1740008)
8.1 [Interaction and directionality](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-1750008.1)
8.2 [Designing the experiment](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-1790008.2)
8.3 [A MIMO TS model with shared rules](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-1800008.3)
[Questions](https://complexsystemsintelligence.github.io/fuzzymbc/book/08-identification-of-mimo-fuzzy-models.html#x13-185000)
9 [Evolving and gradient-trained Takagi–Sugeno models](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1860009)
9.1 [Models that learn while the process runs](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1870009.1)
9.2 [Evolving Takagi–Sugeno models](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1880009.2)
9.3 [Gradient training of TSK models](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1920009.3)
9.4 [Which method when](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-1960009.4)
[Questions](https://complexsystemsintelligence.github.io/fuzzymbc/book/09-evolving-and-gradient-trained-takagi.html#x14-198000)
