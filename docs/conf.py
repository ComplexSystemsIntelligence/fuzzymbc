"""Sphinx configuration of the fuzzymbc documentation."""

import os
import sys
from datetime import date

sys.path.insert(0, os.path.abspath("../src"))

import fuzzymbc  # noqa: E402

project = "fuzzymbc"
author = "János Abonyi"
copyright = f"{date.today().year}, {author}"
release = fuzzymbc.__version__
version = release

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.intersphinx",
    "sphinx.ext.mathjax",
    "sphinx.ext.viewcode",
    "numpydoc",
    "sphinx_gallery.gen_gallery",
    "sphinx_copybutton",
    "sphinx_design",
    "myst_parser",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
source_suffix = {".rst": "restructuredtext", ".md": "markdown"}

# --- autodoc / autosummary / numpydoc -------------------------------------
autosummary_generate = True
autodoc_default_options = {"members": True, "inherited-members": False, "show-inheritance": True}
autodoc_typehints = "none"
numpydoc_show_class_members = False
numpydoc_class_members_toctree = False
numpydoc_xref_param_type = True

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "scipy": ("https://docs.scipy.org/doc/scipy/", None),
    "sklearn": ("https://scikit-learn.org/stable/", None),
    "pandas": ("https://pandas.pydata.org/docs/", None),
    "matplotlib": ("https://matplotlib.org/stable/", None),
    "control": ("https://python-control.readthedocs.io/en/latest/", None),
    "fuzzyclust": ("https://complexsystemsintelligence.github.io/fuzzyclust", None),
}

# --- sphinx-gallery ---------------------------------------------------------
sphinx_gallery_conf = {
    "examples_dirs": "../examples",
    "gallery_dirs": "auto_examples",
    "filename_pattern": r"/plot_",
    "within_subsection_order": "FileNameSortKey",
    "subsection_order": "ExplicitOrder",
    "download_all_examples": True,
    "remove_config_comments": True,
    "matplotlib_animations": False,
    "image_scrapers": ("matplotlib",),
    "reference_url": {"fuzzymbc": None},
    "backreferences_dir": os.path.join("api", "generated"),
    "doc_module": ("fuzzymbc",),
    "inspect_global_variables": False,
    "binder": {
        "org": "ComplexSystemsIntelligence",
        "repo": "fuzzymbc",
        "branch": "main",
        "binderhub_url": "https://mybinder.org",
        "dependencies": "../binder/requirements.txt",
        "notebooks_dir": "notebooks",
        "use_jupyter_lab": True,
    },
    "promote_jupyter_magic": True,
    "first_notebook_cell": "%pip install -q fuzzymbc",
    "default_thumb_file": os.path.join(os.path.dirname(__file__), "_static", "logo.png"),
}
from sphinx_gallery.sorting import ExplicitOrder  # noqa: E402

sphinx_gallery_conf["subsection_order"] = ExplicitOrder(
    [
        "../examples/00_fuzzy_systems",
        "../examples/01_structures",
        "../examples/02_dynamic",
        "../examples/03_prior_knowledge",
        "../examples/04_antecedents_structure",
        "../examples/05_mmf",
        "../examples/06_block_oriented",
        "../examples/07_mimo",
        "../examples/08_online_learning",
        "../examples/09_inverse_control",
        "../examples/10_predictive_control",
        "../examples/11_multivariable_mpc",
        "../examples/12_block_oriented_control",
        "../examples/13_adaptive_control",
        "../examples/14_stability_pdc",
    ]
)

# --- HTML -------------------------------------------------------------------
html_theme = "pydata_sphinx_theme"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
# program links (Colab, Binder, downloads, GitHub sources) and external links open in a new tab
html_js_files = ["new-tab.js"]
html_logo = "_static/logo.svg"
html_favicon = "_static/favicon.png"
html_title = "fuzzymbc"
html_theme_options = {
    "github_url": "https://github.com/ComplexSystemsIntelligence/fuzzymbc",
    "logo": {"text": "fuzzymbc"},
    # common link of the ComplexSystemsIntelligence open-textbook series
    "external_links": [
        {"name": "All textbooks", "url": "https://complexsystemsintelligence.github.io/#textbooks"},
    ],
    "navbar_end": ["theme-switcher", "navbar-icon-links"],
    "show_toc_level": 2,
    "navigation_with_keys": False,
    "secondary_sidebar_items": ["page-toc", "sourcelink"],
    "footer_start": ["copyright"],
    "footer_end": ["sphinx-version"],
}
html_context = {"github_user": "ComplexSystemsIntelligence", "github_repo": "fuzzymbc", "github_version": "main", "doc_path": "docs"}
mathjax3_config = {"tex": {"macros": {"bm": ["\\boldsymbol{#1}", 1]}}}

# GoatCounter page-view counter (added by add_goatcounter.py)
html_js_files = list(globals().get("html_js_files", [])) + [
    ("https://gc.zgo.at/count.js", {"async": "async", "data-goatcounter": "https://complexsystemsintelligence.goatcounter.com/count"}),
]

# --- search and AI-assistant metadata (docs/_ext/csi_seo.py) -----------------
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402

_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "_ext"))
extensions = list(extensions) + ["csi_seo"]
