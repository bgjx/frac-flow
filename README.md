[![Follow me on Twitter](https://img.shields.io/badge/Follow-@zakki_edelo-blue?logo=x&logoColor=white&style=flat)](https://twitter.com/zakki_edelo)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-arham_zakki-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/arhamzakki)
[![CI](https://github.com/bgjx/computational-geophysics-template/actions/workflows/ci.yml/badge.svg)](https://github.com/bgjx/computational-geophysics-template/actions/workflows/ci.yml)
[![GitHub Issues](https://img.shields.io/github/issues/bgjx/computational-geophysics-template?style=flat)](https://github.com/bgjx/computational-geophysics-template/issues)
[![GitHub Commits](https://img.shields.io/github/last-commit/bgjx/computational-geophysics-template?style=flat)](https://github.com/bgjx/computational-geophysics-template/commits/main/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?style=flat&logo=python)](https://www.python.org/)
[![PostGIS](https://img.shields.io/badge/PostGIS-17--3.5-336791?style=flat&logo=postgresql&logoColor=white)](https://postgis.net/)


## What is it?

**computational-geophysics-template** is my go-to starting point for any computational geophysics application: seismology, microseismic monitoring, seismic processing, potential-field methods, geodesy, geotechnics, or anything else that mixes numerical methods with geo-referenced data.

It ships a reproducible development environment (devcontainer, Docker, `uv`, `ruff`, `just`), a sensible directory layout for data-driven geophysical work, and a local **PostGIS** database for when plain files stop being enough.

Contact the developer: Arham Zakki Edelo (edelo.arham@gmail.com)

* [Using the Template](#Using-the-Template)
* [Installation](#Installation)
* [Daily Workflow](#Daily-Workflow)
* [Documentation](#Documentation)
* [Project Structure](#Project-Structure)
* [Local PostGIS Database](#Local-PostGIS-Database)
* [Scope of Capabilities](#Scope-of-Capabilities)
* [References](#References)
* [Contributing](#Contributing)
* [Report Bugs](#Report-Bugs)


--------------
### Links

- **Documentation**: [Visit Docs Page](https://bgjx.github.io/computational-geophysics-template/)

--------------
### Using the Template

Create a new repository from this template on GitHub (**Use this template**), clone it, then rename the project and Python package in one step:

```bash
    just init-project my-app my_app
    uv lock
```

This replaces `computational-geophysics-template` / `geoapp` everywhere and renames `src/geoapp` to `src/my_app`. Afterwards rewrite the "What is it?" section of this README and trim the optional dependencies you do not need.

--------------
### Installation

#### Option 1: Devcontainer (recommended)

Requires Docker and VS Code with the *Dev Containers* extension.

```bash
    git clone https://github.com/bgjx/computational-geophysics-template.git
    cd computational-geophysics-template
    code .
```

Choose **Reopen in Container**. The container installs every dependency with `uv sync --all-extras`, and the PostGIS database starts alongside it. Python 3.12, `uv`, `just`, `ruff`, GDAL/PROJ/GEOS tools and a matching `psql` client are preinstalled.

#### Option 2: Local with uv

Requires [uv](https://docs.astral.sh/uv/) and [just](https://just.systems).

```bash
    uv sync --all-extras
    cp .env.example .env
```

Install only what you need instead of all extras, for example `uv sync --extra db --extra seismic`.

| Extra | Contents |
| --- | --- |
| `db` | SQLAlchemy, GeoAlchemy2, psycopg |
| `seismic` | ObsPy, segyio |
| `raster` | rasterio, rioxarray |
| `viz` | Plotly, Cartopy |

--------------
### Daily Workflow

Run `just` to list every recipe. The most used:

```bash
    just setup        # uv sync --all-extras
    just check        # ruff lint + format check (what CI runs)
    just fmt          # format code
    just test         # pytest with coverage
    just docs         # build the Sphinx docs into docs/_build/html
    just bump minor   # bump the version in pyproject.toml (patch/minor/major)
    just docs-live    # serve docs on :8000 with auto-reload
    just lab          # JupyterLab on :8888
    just up           # start dev container + PostGIS
    just db-psql      # psql into the local database
    just db-dump      # dump database to data/processed/db.dump
    just db-reset     # DESTROY and recreate the database from db/init/*.sql
```

--------------
### Documentation

The docs are built with [Sphinx](https://www.sphinx-doc.org) (Furo theme, MyST, autodoc) and published to GitHub Pages by `.github/workflows/docs.yml` when a version tag is pushed (`git tag v0.1.1 && git push origin v0.1.1`). Enable it once under **Settings → Pages → Source: GitHub Actions**, and under **Settings → Environments → github-pages** allow deployments from `v*` tags.

```bash
    just docs         # build into docs/_build/html (warnings are errors)
    just docs-live    # live-reloading server on http://127.0.0.1:8000
```

API pages are generated from the NumPy-style docstrings in `src/geoapp`; to document a new module add `docs/reference/<module>.rst` and list it in `docs/reference/index.rst`.

--------------
### Project Structure

```text
    .
    ├── .devcontainer/        # VS Code devcontainer (extensions, settings, post-create)
    ├── .github/workflows/    # CI (ruff + pytest) and docs publishing
    ├── configs/              # Run configurations (YAML/INI/TOML), parameter presets
    ├── data/                 # raw, interim, processed, external (git-ignored)
    ├── db/                   # SQL bootstrap for PostGIS
    ├── docs/                 # Sphinx documentation
    ├── models/               # Velocity / earth models, trained ML weights
    ├── notebooks/            # Exploratory notebooks (not linted)
    ├── results/              # Generated figures and tables (git-ignored)
    ├── scripts/              # One-off and CLI scripts
    ├── src/                  # Python package: io, processing, modeling, visualization, db
    ├── tests/                # pytest suite
    ├── Dockerfile
    ├── docker-compose.yml    # dev container (app) + PostGIS (db)
    ├── justfile
    ├── pyproject.toml
    └── ruff.toml
```

`data/`, `models/checkpoints/` and `results/` are git-ignored except for their folder skeleton, so large files never end up in history.

--------------
### Local PostGIS Database

`docker-compose.yml` defines a `db` service running `postgis/postgis:17-3.5`, started together with the devcontainer (or alone with `just db-up`).

| Setting | Default |
| --- | --- |
| Host / port | `localhost:5432` (inside the devcontainer: `db:5432`) |
| User / password | `geo` / `geo` |
| Database | `geodb` |

Override them by copying `.env.example` to `.env`. The app reads the connection string from `DATABASE_URL` (see [config.py](src/geoapp/config.py)):

```python
    from geoapp.db import get_engine
    import geopandas as gpd

    engine = get_engine()
    stations = gpd.read_postgis("SELECT * FROM geo.station", engine, geom_col="geom")
```

`db/init/*.sql` runs once when the data volume is first created and enables `postgis`, `postgis_raster`, `postgis_topology`, `pg_trgm` and `btree_gist`, plus a generic `raw` / `geo` / `results` schema layout with `station`, `event`, `survey_area` and `line_feature` tables (SRID 4326, GiST indexed). Edit these files for each app, then run `just db-reset` to apply them. The data lives in the `pgdata` Docker volume and survives `just down`.

Integration tests (`@pytest.mark.integration`) use this database when `DATABASE_URL` is set and skip themselves otherwise; `just test-unit` leaves them out.

--------------
### Scope of Capabilities

Below are the building blocks the template is prepared for:

- **1. Seismology & microseismic**: waveform I/O and processing through ObsPy, SEG-Y through segyio, event/station catalogs in PostGIS.
- **2. Geospatial**: coordinate transforms (pyproj), vector geometry (shapely, geopandas), rasters (rasterio, rioxarray), spatial queries (PostGIS).
- **3. Numerical computing**: NumPy, SciPy, xarray for gridded and multi-dimensional data; Fortran/C compilers in the image for packages that build from source.
- **4. Visualization**: Matplotlib, Plotly, Cartopy, JupyterLab.
- **5. Quality**: ruff linting/formatting, pytest with coverage, CI on every push.

Only the core dependencies (numpy, scipy, pandas, xarray, matplotlib, pyproj, shapely, geopandas, pydantic) are installed by default; everything else is an opt-in extra.

--------------
### References

Starting points for the methods this template is typically used with:

* Aki, K., & Richards, P. G. (2002). Quantitative Seismology (2nd ed.). University Science Books.
* Havskov, J. dan Ottemoller, L. (2010), Routine Data Processing in Earthquake Seismology, Springer Netherlands, Dordrecht. http://doi.org/10.1007/978-90-481-8697-6.
* Maxwell, S. (2014), Microseismic Imaging of Hydraulic Fracturing: Improved Engineering of Unconventional Shale Reservoirs, Society of Exploration Geophysicists, US.
* Beyreuther, M. et al. (2010), ObsPy: A Python Toolbox for Seismology, Seismological Research Letters, 81(3), 530–533. https://doi.org/10.1785/gssrl.81.3.530

Replace this list with the references of the application you build.

--------------
### Contributing
We kindly welcome contributions to **computational-geophysics-template!** To get started, follow these steps:

- **Fork this Repository**: Clone the project to your GitHub account by forking it here https://github.com/bgjx/computational-geophysics-template.git
- **Clone Locally**: Download your forked repository to your machine using:
    ```bash
        git clone https://github.com/your-username/computational-geophysics-template.git
    ```
- **Create a Branch**: Work on your changes in a new branch:
    ```bash
        git checkout -b your-feature-branch
    ```
- **Make Changes**: Implement your improvements or fixes, ensuring they align with the project's goals, or even new revolutionized ideas (you can contact the developer if you will by mail to edelo.arham@gmail.com)

- **Test Your Code**: Run `just check` and `just test` before pushing.
- **Commit & Push**: Save your work and push it to your fork:
    ```bash
        git add .
        git commit -m "Describe your changes here"
        git push origin your-feature-branch
    ```
- **Submit and Pull Request**: Open the pull request (PR) on the original repository, detailing your changes and their purpose.

**Who can contributes ?**
* **Geophysicist/Seismologist**: To validate and improve the scientific methods built on this template.
* **Python Developer**: To optimize code or expand features.
* **Data Scientist**: To refine algorithms to handle larger datasets effectively.
* **ML/AI Engineer**: To revolutionized the methods to Artificial Intelligence approach.
* **Open-Source Enthusiast**: Anyone passionate about python programming and scientific research.

--------------
### Report Bugs
If you encounter any issues, please report them here: [Report Bugs](https://github.com/bgjx/computational-geophysics-template/issues). To help maintainer address the problem efficiently, include the following details:

- Your operating system and Python Version(e.g., Ubuntu 24.04 Python 3.12)
- A detailed description of the bug, including steps to reproduce it and any error messages.

Your contributions is crucial for improving the tool!
