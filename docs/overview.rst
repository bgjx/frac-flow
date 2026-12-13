Overview
========

What it is
----------

``computational-geophysics-template`` ships three things:

* a reproducible development environment (devcontainer, Docker, ``uv``, ``ruff``,
  ``just``);
* a directory layout for data-driven geophysical work, where raw data, models and
  results never mix;
* a local **PostGIS** database for when plain files stop being enough.

The Python package (``geoapp``) is intentionally thin. It provides the skeleton
into which application code is placed.

Package layout
--------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Module
     - Purpose
   * - :mod:`geoapp.config`
     - Project paths and environment-driven settings.
   * - :mod:`geoapp.io`
     - Readers and writers for SEG-Y, miniSEED, GeoTIFF, CSV, ...
   * - :mod:`geoapp.processing`
     - Filtering, resampling, rotation, gridding, quality control.
   * - :mod:`geoapp.modeling`
     - Forward modelling, inversion, ray tracing and other numerical methods.
       Includes example pydantic rock models (:mod:`geoapp.modeling.rocks`).
   * - :mod:`geoapp.visualization`
     - Sections, maps, spectra and diagnostic plots.
   * - :mod:`geoapp.db`
     - PostGIS engine and helpers (needs the ``db`` extra).

Data flow
---------

Data moves in one direction through the project folders::

    data/raw  ->  data/interim  ->  data/processed  ->  results/{figures,tables}

* ``data/raw`` is immutable source data.
* ``data/interim`` holds intermediate artefacts and caches.
* ``data/processed`` holds analysis-ready datasets and database dumps.
* ``results`` holds generated figures and tables.

All of these locations are available in code through :data:`geoapp.config.PATHS`,
so scripts never hard-code relative paths.

Optional dependencies
---------------------

Only the numerical and geospatial core (NumPy, SciPy, pandas, xarray, Matplotlib,
pyproj, Shapely, GeoPandas, pydantic) is installed by default. Everything else is an opt-in
extra:

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Extra
     - Contents
   * - ``db``
     - SQLAlchemy, GeoAlchemy2, psycopg
   * - ``seismic``
     - ObsPy, segyio
   * - ``raster``
     - rasterio, rioxarray
   * - ``viz``
     - Plotly, Cartopy

Design principles
-----------------

* **Reproducible.** The environment is locked (``uv.lock``) and containerised.
* **Data stays out of git.** Only the folder skeleton is versioned.
* **Small, testable modules.** Each sub-package has one responsibility and its own
  page in the :doc:`reference/index`.
* **Quality gates on every push.** ``ruff`` and ``pytest`` run in CI.
