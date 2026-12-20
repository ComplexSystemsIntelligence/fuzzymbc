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

| **DOI:** `10.5281/zenodo.25443438 <https://doi.org/10.5281/zenodo.25443438>`__ (Zenodo; package and book)
| **Install the package:** ``pip install fuzzymbc``

`Read it online <book/index.html>`__, with a link to Google Colab next to
every figure computed by an example script, or download the
`PDF <fuzzymbc-book.pdf>`__ (266 pages) or the `EPUB <fuzzymbc-book.epub>`__
for e-book readers. All three editions are generated from the same LaTeX
source.

Contents
--------

**Part I, Foundations.** Control tasks, signals, control loops and PID
control; first-principles, data-driven and fuzzy models; fuzzy sets, rule
bases, Mamdani and Takagi--Sugeno inference, interpolation, local and global
interpretation, linearization and inversion, with their Python
representation; discrete-time dynamic models from impulse and step responses
to ARX, state-space, MIMO, NARX/NOE, fuzzy NARX and block-oriented models.

**Part II, Identification.** The identification problem, least squares,
global and local estimation of fuzzy models, recursive least squares and
prior knowledge as constraints; antecedents by fuzzy clustering (FCM,
Gustafson--Kessel, Gath--Geva), operating regimes, RBF interpretation and
structure selection; Delaunay-based (MMF) models; block-oriented fuzzy
models; multivariable models; evolving and gradient-trained models.

**Part III, Control.** The rule-based fuzzy PI controller, inverse-model and
internal model control; model predictive control step by step, with the
framework separated from the DMC and GPC algorithms (CARIMA model,
Diophantine predictor) and nonlinear MPC; multivariable MPC of a
distillation column; control with block-oriented models; adaptive grey-box
control; stability and parallel distributed compensation.

Appendices: process models, migration from the MATLAB programs, catalog of
the example scripts.

The editions are built from the ``book/`` directory of the repository:
``book/build.sh`` (PDF), ``python book/epub/make_epub.py`` (EPUB) and
``python book/web/make_web.py`` (web edition).
