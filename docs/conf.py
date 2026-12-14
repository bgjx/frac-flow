"""Sphinx configuration for FracFlow.

Build with ``just docs`` (or ``uv run sphinx-build -W --keep-going -b html docs docs/_build/html``).
"""

from __future__ import annotations

import re
from datetime import date

from pydantic import BaseModel

from fracflow import __version__

# -- Project information ----------------------------------------------------

project = "FracFlow"
author = "Arham Zakki Edelo"
copyright = f"{date.today().year}, {author}"  # noqa: A001
release = __version__
version = ".".join(release.split(".")[:2])

# -- General configuration --------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "myst_parser",
    "sphinx_copybutton",
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
root_doc = "index"
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]
default_role = "py:obj"
nitpicky = True
# sqlalchemy.Engine is the public alias; the inventory only lists sqlalchemy.engine.Engine.
nitpick_ignore = [("py:class", "sqlalchemy.Engine")]
# numpy documents its typing aliases as py:data, which py:class cross-references cannot match.
nitpick_ignore_regex = [
    (r"py:class", r"(numpy\.typing\.)?(DTypeLike|ArrayLike|NDArray)"),
    # Signatures keep the ``np.`` alias of string annotations (``from __future__ import
    # annotations``); Sphinx cannot link them inside unions, but they render readably.
    (r"py:class", r"np\..+"),
]

# -- Autodoc / autosummary / napoleon ---------------------------------------

autosummary_generate = True
autodoc_member_order = "bysource"
autodoc_typehints = "signature"
autodoc_preserve_defaults = True
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
    "exclude-members": "model_config",
}
# Docstrings follow the NumPy convention only (enforced by ruff, see ruff.toml).
napoleon_numpy_docstring = True
napoleon_google_docstring = False
napoleon_preprocess_types = True
autodoc_type_aliases = {
    "np.ndarray": "numpy.ndarray",
    "DTypeLike": "numpy.typing.DTypeLike",
    "ArrayLike": "numpy.typing.ArrayLike",
    "NDArray": "numpy.typing.NDArray",
}

# Optional extras that may be missing when the docs are built.
autodoc_mock_imports = [
    "sqlalchemy",
    "geoalchemy2",
    "psycopg",
    "h5netcdf",
    "pyproj",
    "shapely",
    "geopandas",
    "plotly",
    "ipywidgets",
]

# -- Cross-references to other projects -------------------------------------

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "scipy": ("https://docs.scipy.org/doc/scipy/", None),
    "pandas": ("https://pandas.pydata.org/docs/", None),
    "xarray": ("https://docs.xarray.dev/en/stable/", None),
    "geopandas": ("https://geopandas.org/en/stable/", None),
    "matplotlib": ("https://matplotlib.org/stable/", None),
    "sqlalchemy": ("https://docs.sqlalchemy.org/en/20/", None),
    "pydantic": ("https://docs.pydantic.dev/latest/", None),
}

# -- MyST (Markdown) ---------------------------------------------------------

myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3


def _clean_signature(app, what, name, obj, options, signature, return_annotation):
    """Tidy signatures before they are rendered."""
    # Pydantic generates __init__ from the fields; the raw signature is full of
    # Annotated[...]/FieldInfo noise, and the fields are documented under
    # Parameters in the class docstring instead.
    if what == "class" and isinstance(obj, type) and issubclass(obj, BaseModel):
        return "(**data)", None
    # Keep the machine-specific PROJECT_ROOT value out of rendered signatures.
    if signature:
        signature = re.sub(
            r"(?:Posix|Windows)Path\('[^']*'\)", "PROJECT_ROOT", signature
        )
    return signature, return_annotation


def setup(app):
    app.connect("autodoc-process-signature", _clean_signature)


# -- HTML output -------------------------------------------------------------

html_theme = "furo"
html_title = f"{project} {release}"
html_static_path = ["_static"]
html_theme_options = {
    "source_repository": "https://github.com/bgjx/frac-flow",
    "source_branch": "main",
    "source_directory": "docs/",
}
