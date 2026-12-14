Overview
========

What it is
----------

FracFlow investigates how uncertainty in fracture-network geometry and hydraulic
properties controls pressure propagation, injectivity and production in a fractured
reservoir. It is a reusable Python library, not a notebook demonstration: Jupyter
notebooks (Phase 7) only orchestrate the library.

.. note::

   FracFlow is in active, phase-gated development. **Phase 0 (project foundation) is
   delivered**: tooling, package skeleton, conventions and the first utility modules.
   The simulator, fracture models and ensembles arrive in the following phases, see the
   roadmap in the :doc:`design/specification`. All results will be synthetic and
   verified against analytical references, not field forecasts.

Package layout
--------------

A sub-package may import only from its own layer or a lower one (decision D-025).

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Module
     - Purpose
   * - :mod:`fracflow.units`, :mod:`fracflow.errors`, :mod:`fracflow.random`
     - SI constants and conversions, the exception hierarchy, reproducible random
       streams. Available now.
   * - :mod:`fracflow.config`
     - Project paths for scripts and notebooks.
   * - :mod:`fracflow.grid`
     - 2-D Cartesian grid, face geometry, transmissibility (Phase 1-2).
   * - :mod:`fracflow.geology`, :mod:`fracflow.fluids`, :mod:`fracflow.wells`
     - Reservoir properties, fractures and microseismic data, fluid, wells (Phase 1-4).
   * - :mod:`fracflow.simulation`
     - Implicit finite-volume pressure solver and diagnostics (Phase 2).
   * - :mod:`fracflow.analysis`, :mod:`fracflow.ensemble`
     - Engineering analysis, sampling, realisations and ensemble statistics (Phase 3-5).
   * - :mod:`fracflow.io`, :mod:`fracflow.visualization`
     - Data I/O with provenance, plotting (leaf layers).
   * - :mod:`fracflow.db`
     - Optional PostGIS access (needs the ``db`` extra).

Data flow
---------

Data moves in one direction through the project folders::

    data/raw  ->  data/interim  ->  data/processed  ->  results/{figures,tables,ensembles}

* ``data/raw`` is immutable source data, for example microseismic catalogs.
* ``data/interim`` holds intermediate artefacts and caches.
* ``data/processed`` holds analysis-ready datasets and database dumps.
* ``results`` holds generated figures, tables and ensemble outputs.

Experiment configurations (JSON) live in ``configs/``. Scripts and notebooks get these
locations from :data:`fracflow.config.PATHS`; library functions take explicit paths.

Optional dependencies
---------------------

The core installs only NumPy, SciPy, pandas, xarray, Matplotlib and pydantic
(decision D-029). Everything else is an opt-in extra:

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Extra
     - Contents
   * - ``io``
     - h5netcdf, for NetCDF result storage
   * - ``geo``
     - pyproj, Shapely, GeoPandas, for coordinate transforms of real catalogs
   * - ``viz``
     - Plotly, for interactive figures
   * - ``notebook``
     - ipywidgets and Plotly, for the Phase 7 notebooks
   * - ``db``
     - SQLAlchemy, GeoAlchemy2, psycopg, for the optional PostGIS database

Design principles
-----------------

* **Correctness before features.** A numerical result counts only when it agrees with
  an analytical or independent reference within a stated tolerance.
* **Reproducible.** Locked environment, explicit seeds, and provenance on every result.
* **Explicit conventions.** SI units, ``(ny, nx)`` arrays, injection-positive wells and
  non-exceedance percentiles, see :doc:`theory/conventions`.
* **Honest science.** Observations, interpretations, approximations and predictions are
  kept apart. Microseismic events are never treated as fracture surfaces.
* **Small, typed, tested modules**, one page each in the :doc:`reference/index`.
* **Quality gates on every push.** Ruff, mypy, pytest (with doctests) and a docs build
  with warnings as errors run in CI.
