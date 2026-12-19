The book
========

.. image:: _static/book-cover.png
   :width: 220px
   :align: right
   :alt: Cover of Fuzzy Model Identification for Control, second edition
   :target: fuzzymbc-book.pdf

*Fuzzy Model Identification for Control*, second edition, in Python with fuzzymbc,
is the rewritten edition of *Fuzzy Model Identification for Control* (J. Abonyi, Birkhäuser,
2003) and the companion book of the package. Every example of the first
edition is reproduced with the scripts of the :doc:`example gallery
<auto_examples/index>`, and the book adds the methods developed since. It is
published under the CC BY 4.0 license.

`Read it online <book/index.html>`__, with a link to Google Colab next to
every figure computed by an example script, or download the
`PDF <fuzzymbc-book.pdf>`__ (196 pages) or the `EPUB <fuzzymbc-book.epub>`__
for e-book readers. All three editions are generated from the same LaTeX
source.

Contents
--------

**Part I, Fuzzy models.** Introduction: fuzzy models and their roles in
control; fuzzy systems (fuzzy sets, rule bases, Mamdani and Takagi--Sugeno
inference, local and global interpretation, linearization, inversion); the
Python representation of fuzzy models; discrete-time dynamic models (ARX,
OE, NARX, NOE, block-oriented structures); dynamic fuzzy models and
scheduling variables.

**Part II, Identification.** Consequent identification with prior
knowledge; antecedent identification and structure selection;
Delaunay-based (MMF) models; block-oriented fuzzy models; multivariable
models; evolving and gradient-trained models.

**Part III, Control.** Inverse-model and internal model control; model
predictive control explained step by step (receding horizon, prediction
and control horizons, free and forced response, constraints, local linear
and nonlinear MPC); multivariable MPC of a distillation column; control
with block-oriented models; adaptive grey-box control; stability and
parallel distributed compensation.

Appendices: process models, migration from the MATLAB programs, catalog of
the example scripts.

The editions are built from the ``book/`` directory of the repository:
``book/build.sh`` (PDF), ``python book/epub/make_epub.py`` (EPUB) and
``python book/web/make_web.py`` (web edition).
