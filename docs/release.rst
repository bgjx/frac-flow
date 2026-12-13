Release notes
=============

All notable changes are listed here, newest first. The project follows
`Semantic Versioning <https://semver.org>`_ and the layout of
`Keep a Changelog <https://keepachangelog.com>`_.

v0.1.1
------

Stable first release.

Added
^^^^^

* Sphinx documentation (Furo theme, MyST, autodoc) published to GitHub Pages.
* ``just docs``, ``just docs-live`` and ``just docs-clean`` recipes.
* ``geoapp.processing.matrices.zeros_matrix``, the reference example for NumPy-style
  docstrings and doctests.
* ``geoapp.modeling.rocks``: pydantic ``SedimentaryRock`` parent with ``Sandstone``,
  ``Shale`` and ``Limestone`` subclasses, as a small example of validated models.
* ``pydantic`` as a core dependency; ruff enforces NumPy docstrings (``D`` rules).

v0.1.0
------

Initial template release.

Added
^^^^^

* ``geoapp`` package skeleton: ``config``, ``io``, ``processing``, ``modeling``,
  ``visualization`` and ``db``.
* Devcontainer, Docker image and ``docker-compose.yml`` with a PostGIS service.
* ``uv``-managed dependencies with ``db``, ``seismic``, ``raster`` and ``viz``
  extras.
* ``ruff``, ``pytest`` and GitHub Actions CI.
* ``scripts/init_project.py`` to rename the template for a new application.
