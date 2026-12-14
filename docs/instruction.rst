Instructions
============

Installation
------------

Devcontainer (recommended)
^^^^^^^^^^^^^^^^^^^^^^^^^^

Requires Docker and VS Code with the *Dev Containers* extension.

.. code-block:: bash

   git clone https://github.com/bgjx/frac-flow.git
   cd frac-flow
   code .

Choose **Reopen in Container**. Every dependency is installed with
``uv sync --all-extras`` and the optional PostGIS database starts alongside the
container.

Local with uv
^^^^^^^^^^^^^

Requires `uv <https://docs.astral.sh/uv/>`_ (Python 3.11 to 3.13) and
`just <https://just.systems>`_.

.. code-block:: bash

   uv sync --all-extras
   cp .env.example .env

Install only the extras you need instead, for example
``uv sync --extra io --extra geo``.

Daily workflow
--------------

Run ``just`` to list every recipe. The most used:

.. code-block:: bash

   just setup          # uv sync --all-extras
   just check          # ruff lint + format check + mypy (what CI runs)
   just fmt            # format code
   just test           # pytest with coverage and doctests
   just test-unit      # skip database and slow tests
   just test-numerical # numerical verification tests only
   just docs           # build this documentation
   just docs-live      # rebuild and reload the docs while editing
   just lab            # JupyterLab on :8888
   just hooks          # optional git pre-commit hooks

Using the package
-----------------

Convert field units to SI once, at the boundary, and draw reproducible random streams
from one seed:

.. code-block:: python

   from fracflow.random import spawn_generators
   from fracflow.units import BAR, MILLIDARCY

   permeability = 100 * MILLIDARCY  # m^2
   initial_pressure = 250 * BAR  # Pa
   rng_a, rng_b = spawn_generators(20261213, 2)

Project paths for scripts and notebooks come from :data:`fracflow.config.PATHS`:

.. code-block:: python

   from fracflow.config import PATHS

   catalogs = sorted(PATHS.data_raw.glob("*.csv"))
   PATHS.figures.mkdir(parents=True, exist_ok=True)

Optional PostGIS database
-------------------------

The template database is kept for later phases (decision D-020). ``docker-compose.yml``
defines a ``db`` service running ``postgis/postgis:17-3.5``; start it with
``just db-up``. The connection string is read from the ``DATABASE_URL`` environment
variable (see :func:`fracflow.config.database_url`):

.. code-block:: python

   from fracflow.db import get_engine

   engine = get_engine()

``db/init/*.sql`` runs once, when the data volume is first created. Edit these files and
run ``just db-reset`` to apply them. Tests that need the database carry the ``db`` marker
and are skipped when ``DATABASE_URL`` is not set.

.. warning::

   ``just db-reset`` destroys the database volume.

Building these docs
-------------------

.. code-block:: bash

   just docs         # one-off build into docs/_build/html
   just docs-live    # live-reloading server on http://127.0.0.1:8000

The build treats warnings as errors, so a broken cross-reference fails the build. CI
builds the docs on every push, and ``.github/workflows/docs.yml`` publishes them to
GitHub Pages when a version tag is pushed:

.. code-block:: bash

   git tag v0.1.0
   git push origin v0.1.0

Enable it once under *Settings -> Pages -> Source: GitHub Actions*, and under
*Settings -> Environments -> github-pages* allow deployments from ``v*`` tags.

.. _releasing:

Releasing
---------

The version lives only in ``pyproject.toml``. ``fracflow.__version__`` and the docs
title read it from the installed package, so there is nothing else to edit:

.. code-block:: bash

   just bump minor           # or patch / major; updates pyproject.toml and uv.lock
   # add a section for the new version to docs/release.rst
   git commit -am "release v0.2.0"
   git tag v0.2.0
   git push origin main v0.2.0

The tag name is the version with a ``v`` prefix, and it triggers the docs deployment
described above.

To document a new module, add a ``docs/reference/<module>.rst`` page and list it in
``docs/reference/index.rst``.
