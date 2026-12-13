Instructions
============

Using the template
------------------

Create a new repository from the template on GitHub (**Use this template**), clone
it, then rename the project and the Python package in one step:

.. code-block:: bash

   just init-project my-app my_app
   uv lock

This replaces ``computational-geophysics-template`` and ``geoapp`` everywhere
(including these docs) and renames ``src/geoapp`` to ``src/my_app``.

Installation
------------

Devcontainer (recommended)
^^^^^^^^^^^^^^^^^^^^^^^^^^

Requires Docker and VS Code with the *Dev Containers* extension.

.. code-block:: bash

   git clone https://github.com/bgjx/computational-geophysics-template.git
   cd computational-geophysics-template
   code .

Choose **Reopen in Container**. Every dependency is installed with
``uv sync --all-extras`` and the PostGIS database starts alongside the container.

Local with uv
^^^^^^^^^^^^^

Requires `uv <https://docs.astral.sh/uv/>`_ and `just <https://just.systems>`_.

.. code-block:: bash

   uv sync --all-extras
   cp .env.example .env

Install only the extras you need instead, for example
``uv sync --extra db --extra seismic``.

Daily workflow
--------------

Run ``just`` to list every recipe. The most used:

.. code-block:: bash

   just setup        # uv sync --all-extras
   just check        # ruff lint + format check (what CI runs)
   just fmt          # format code
   just test         # pytest with coverage
   just docs         # build this documentation
   just docs-live    # rebuild and reload the docs while editing
   just lab          # JupyterLab on :8888

Using the package
-----------------

Project paths come from :data:`geoapp.config.PATHS`:

.. code-block:: python

   from geoapp.config import PATHS

   raw_files = sorted(PATHS.data_raw.glob("*.sgy"))
   PATHS.figures.mkdir(parents=True, exist_ok=True)

Local PostGIS database
----------------------

``docker-compose.yml`` defines a ``db`` service running ``postgis/postgis:17-3.5``.
Start it with ``just db-up``. The connection string is read from the
``DATABASE_URL`` environment variable (see :func:`geoapp.config.database_url`):

.. code-block:: python

   import geopandas as gpd

   from geoapp.db import get_engine

   engine = get_engine()
   stations = gpd.read_postgis("SELECT * FROM geo.station", engine, geom_col="geom")

``db/init/*.sql`` runs once, when the data volume is first created. Edit these
files for each application and run ``just db-reset`` to apply them.

.. warning::

   ``just db-reset`` destroys the database volume.

Building these docs
-------------------

.. code-block:: bash

   just docs         # one-off build into docs/_build/html
   just docs-live    # live-reloading server on http://127.0.0.1:8000

The build treats warnings as errors, so a broken cross-reference fails the build. The
documentation is published to GitHub Pages by ``.github/workflows/docs.yml`` when a
version tag is pushed:

.. code-block:: bash

   git tag v0.1.1
   git push origin v0.1.1

Enable it once under *Settings -> Pages -> Source: GitHub Actions*, and under
*Settings -> Environments -> github-pages* allow deployments from ``v*`` tags.
Run ``just docs`` locally before tagging, since pushes to branches do not build the
docs.

.. _releasing:

Releasing
---------

The version lives only in ``pyproject.toml``. ``geoapp.__version__`` and the docs
title read it from the installed package, so there is nothing else to edit:

.. code-block:: bash

   just bump minor           # or patch / major; updates pyproject.toml and uv.lock
   # add a section for the new version to docs/release.rst
   git commit -am "release v0.2.0"
   git tag v0.2.0
   git push origin main v0.2.0

The tag name is the version with a ``v`` prefix, and it triggers the docs
deployment described above.

To document a new module, add a ``docs/reference/<module>.rst`` page and list it in
``docs/reference/index.rst``.
