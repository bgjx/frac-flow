Release notes
=============

All notable changes are listed here, newest first. The project follows
`Semantic Versioning <https://semver.org>`_ and the layout of
`Keep a Changelog <https://keepachangelog.com>`_. Versions below 1.0.0 are
pre-release: one minor version per completed roadmap phase.

v0.1.1
------

Documentation-only patch release. It also republishes the documentation site, whose
first deployment failed because GitHub Pages was not yet enabled.

Changed
^^^^^^^

* Design documentation, specification v1.2: a machine-learning surrogate phase is added
  (new Phase 6, Section 17), the Jupyter application and the release move to Phases 7
  and 8, and optional research extensions (inverse estimation, microseismic ML) become
  Phase 9 (D-033 to D-037). No code changes.

v0.1.0
------

Phase 0, project foundation. FracFlow starts from the
`computational-geophysics-template <https://github.com/bgjx/computational-geophysics-template>`_
at its v0.1.1.

Added
^^^^^

* ``fracflow`` package (distribution ``frac-flow``) with the layered sub-package
  skeleton: ``grid``, ``geology``, ``fluids``, ``wells``, ``simulation``,
  ``ensemble``, ``analysis``, ``io``, ``visualization`` and the optional ``db``.
* :mod:`fracflow.units`: SI constants and field-unit conversion factors (D-024).
* :mod:`fracflow.errors`: exception hierarchy (D-026).
* :mod:`fracflow.random`: reproducible ``SeedSequence``-based random streams and seed
  lineage for provenance (D-014).
* Architecture test enforcing the one-way dependency direction (D-025).
* Design documentation: the :doc:`specification <design/specification>`, the
  :doc:`decision log <design/decisions>` and the :doc:`theory/conventions` page.
* ``mypy`` (strict, with the pydantic plugin), ``hypothesis``, ``pre-commit``
  (optional) and ``just typecheck``, ``just test-numerical``, ``just test-db`` and
  ``just hooks`` recipes.
* Test layout ``tests/{unit,integration,numerical,regression,fixtures}`` with the
  ``numerical``, ``regression``, ``slow`` and ``db`` markers (D-018).
* CI jobs for lint and types, tests on Python 3.11 to 3.13, a docs build with warnings
  as errors, and database tests against PostGIS (D-020, D-022).
* Copilot custom agents and skills under ``.github/`` for phase-gated development.

Changed
^^^^^^^

* The core dependencies are trimmed to NumPy, SciPy, pandas, xarray, Matplotlib and
  pydantic. Optional extras are ``io``, ``geo``, ``viz``, ``notebook`` and ``db``
  (D-029).

Removed
^^^^^^^

* The template's example modules (``modeling.rocks``, ``processing.matrices``), the
  ``seismic`` and ``raster`` extras, and the project renaming script.
