[![CI](https://github.com/bgjx/frac-flow/actions/workflows/ci.yml/badge.svg)](https://github.com/bgjx/frac-flow/actions/workflows/ci.yml)
[![GitHub Issues](https://img.shields.io/github/issues/bgjx/frac-flow?style=flat)](https://github.com/bgjx/frac-flow/issues)
[![GitHub Commits](https://img.shields.io/github/last-commit/bgjx/frac-flow?style=flat)](https://github.com/bgjx/frac-flow/commits/main/)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.11%E2%80%933.13-blue?style=flat&logo=python)](https://www.python.org/)
[![Follow me on Twitter](https://img.shields.io/badge/Follow-@zakki_edelo-blue?logo=x&logoColor=white&style=flat)](https://twitter.com/zakki_edelo)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-arham_zakki-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/arhamzakki)


## What is it?

**FracFlow** is a scientific Python package for **microseismic-constrained, ensemble-based modelling of fractured reservoirs**. It investigates how uncertainty in fracture-network geometry and hydraulic properties controls pressure propagation, injectivity and production, starting with a synthetic naturally fractured geothermal reservoir.

It combines a verified finite-volume pressure simulator, stochastic fracture networks, wells, Monte Carlo and Latin hypercube ensembles, and explicit uncertainty quantification, with Jupyter notebooks as the interactive layer on top of the library.

> **Status: pre-alpha, phase-gated development.** Phase 0 (project foundation) is delivered: tooling, package skeleton, conventions and the first utility modules (`units`, `errors`, `random`). The simulator, fracture models and ensembles arrive phase by phase, see the [roadmap](docs/design/specification.md). Results will be synthetic and verified against analytical references. They are not field forecasts.

Built from the author's computational-geophysics template. Contact: Arham Zakki Edelo (edelo.arham@gmail.com)

* [Installation](#Installation)
* [Daily Workflow](#Daily-Workflow)
* [Quick Look](#Quick-Look)
* [Conventions](#Conventions)
* [Roadmap](#Roadmap)
* [Documentation](#Documentation)
* [Project Structure](#Project-Structure)
* [Optional PostGIS Database](#Optional-PostGIS-Database)
* [Scientific Integrity](#Scientific-Integrity)
* [References](#References)
* [Contributing](#Contributing)
* [Report Bugs](#Report-Bugs)


--------------
### Links

- **Documentation**: [Visit Docs Page](https://bgjx.github.io/frac-flow/)
- **Specification**: [docs/design/specification.md](docs/design/specification.md) and the [decision log](docs/design/decisions.md)

--------------
### Installation

#### Option 1: Devcontainer (recommended)

Requires Docker and VS Code with the *Dev Containers* extension.

```bash
    git clone https://github.com/bgjx/frac-flow.git
    cd frac-flow
    code .
```

Choose **Reopen in Container**. The container installs every dependency with `uv sync --all-extras`, and the optional PostGIS database starts alongside it. Python 3.12, `uv`, `just` and `ruff` are preinstalled.

#### Option 2: Local with uv

Requires [uv](https://docs.astral.sh/uv/) and [just](https://just.systems).

```bash
    uv sync --all-extras
    cp .env.example .env
```

The core installs only NumPy, SciPy, pandas, xarray, Matplotlib and pydantic. Install other capabilities on demand, for example `uv sync --extra io --extra geo`.

| Extra | Contents |
| --- | --- |
| `io` | h5netcdf (NetCDF result storage) |
| `geo` | pyproj, Shapely, GeoPandas (coordinate transforms of real catalogs) |
| `viz` | Plotly (interactive figures) |
| `notebook` | ipywidgets, Plotly (Phase 7 notebooks) |
| `db` | SQLAlchemy, GeoAlchemy2, psycopg (optional PostGIS) |

--------------
### Daily Workflow

Run `just` to list every recipe. The most used:

```bash
    just setup          # uv sync --all-extras
    just check          # ruff lint + format check + mypy (what CI runs)
    just fmt            # format code
    just test           # pytest with coverage and doctests
    just test-unit      # skip database and slow tests
    just test-numerical # numerical verification tests only
    just docs           # build the Sphinx docs into docs/_build/html
    just docs-live      # serve docs on :8000 with auto-reload
    just bump minor     # bump the version in pyproject.toml (patch/minor/major)
    just lab            # JupyterLab on :8888
    just hooks          # optional git pre-commit hooks
```

--------------
### Quick Look

Field units are converted to SI once, at the boundary, and every stochastic experiment is reproducible from one seed:

```python
    from fracflow.random import seed_lineage, make_seed_sequence, spawn_generators
    from fracflow.units import BAR, CENTIPOISE, MILLIDARCY

    permeability = 100 * MILLIDARCY  # m^2
    pressure = 250 * BAR  # Pa
    viscosity = 0.5 * CENTIPOISE  # Pa.s

    rng_a, rng_b = spawn_generators(20261213, 2)  # independent, reproducible streams
    print(seed_lineage(make_seed_sequence(20261213)))
```

--------------
### Conventions

These are binding across the code base (details in the [conventions page](docs/theory/conventions.md)):

- **SI units** in the core; field units are converted at input only.
- **Arrays** are `(ny, nx)`, C order, `float64`; linear cell index `k = j * nx + i`.
- **Wells:** `Q > 0` injection, `Q < 0` production.
- **Fracture azimuth:** degrees clockwise from north, axial in [0, 180).
- **Percentiles** are non-exceedance: P90 is the 90th percentile (the opposite of SPE-PRMS exceedance), and every API and plot says so.
- **Randomness:** `numpy.random.Generator` derived from `SeedSequence`; never global seeding.
- **Layering:** `units, errors, random → grid → geology, fluids, wells → simulation → analysis, ensemble → io, visualization`, enforced by a test.

--------------
### Roadmap

Development proceeds phase by phase, each ending with a report and explicit approval.

| Phase | Scope | Status |
| --- | --- | --- |
| 0 | Project foundation | delivered |
| 1 | Geological domain and grid | planned |
| 2 | Numerical solver, verified against analytical solutions | planned |
| 3 | Fracture-influenced flow (Oda-type upscaling) | planned |
| 4 | Wells and engineering analysis | planned |
| 5 | Ensemble modelling and uncertainty quantification | planned |
| 6 | Machine-learning surrogate, benchmarked against held-out simulator runs | planned |
| 7 | Interactive Jupyter application | planned |
| 8 | Documentation and release (`v1.0.0`) | planned |
| 9 | Optional research extensions (inverse estimation, microseismic ML) | optional |

--------------
### Documentation

The docs are built with [Sphinx](https://www.sphinx-doc.org) (Furo theme, MyST, autodoc) and published to GitHub Pages by `.github/workflows/docs.yml` when a version tag is pushed (`git tag v0.1.0 && git push origin v0.1.0`). Enable it once under **Settings → Pages → Source: GitHub Actions**, and under **Settings → Environments → github-pages** allow deployments from `v*` tags.

```bash
    just docs         # build into docs/_build/html (warnings are errors)
    just docs-live    # live-reloading server on http://127.0.0.1:8000
```

API pages are generated from the NumPy-style docstrings in `src/fracflow`; to document a new module add `docs/reference/<module>.rst` and list it in `docs/reference/index.rst`.

--------------
### Project Structure

```text
    .
    ├── .devcontainer/        # VS Code devcontainer
    ├── .github/              # CI workflows, Copilot agents and skills, repository instructions
    ├── benchmarks/           # Performance scripts (not part of the test suite)
    ├── configs/              # JSON experiment configurations
    ├── data/                 # raw, interim, processed, external (git-ignored)
    ├── db/                   # SQL bootstrap for the optional PostGIS database
    ├── docs/                 # Sphinx documentation: guide, theory, design, API reference
    ├── models/               # Trained surrogate models (checkpoints are git-ignored)
    ├── notebooks/            # Jupyter notebooks, orchestration only (not linted)
    ├── results/              # Generated figures, tables, ensembles (git-ignored)
    ├── scripts/              # One-off and CLI scripts
    ├── src/fracflow/         # units, errors, random, config, grid, geology, fluids, wells,
    │                         # simulation, ensemble, analysis, io, visualization, db
    ├── tests/                # unit, integration, numerical, regression, fixtures
    ├── Dockerfile
    ├── docker-compose.yml    # dev container (app) + PostGIS (db)
    ├── justfile
    ├── pyproject.toml
    └── ruff.toml
```

`data/`, `models/checkpoints/` and `results/` are git-ignored except for their folder skeleton, so large files never end up in history.

--------------
### Optional PostGIS Database

`docker-compose.yml` defines a `db` service running `postgis/postgis:17-3.5`, started together with the devcontainer (or alone with `just db-up`). It is dormant until database-backed catalogs or run management are needed (decision D-020).

| Setting | Default |
| --- | --- |
| User / password | `geo` / `geo` |
| Database | `geodb` |

Override them by copying `.env.example` to `.env`. The app reads the connection string from `DATABASE_URL` (see [config.py](src/fracflow/config.py)). Tests that need the database carry the `db` marker and skip themselves when `DATABASE_URL` is not set; `just test-unit` leaves them out.

--------------
### Scientific Integrity

FracFlow keeps mathematically derived quantities, numerical approximations, synthetic geological assumptions, user-provided observations and model predictions distinct. In particular:

- Equivalent-continuum fractures do not resolve discrete fracture flow.
- Microseismic event locations are never treated as fracture surfaces; they enter only as explicit, parameterised soft constraints.
- Single-phase pressure diffusion does not represent multiphase production.
- Synthetic forecasts are not validated field forecasts, and ensemble uncertainty is conditional on the chosen assumptions.

Numerical correctness is established by comparison with analytical or independent references with stated tolerances, never by the fact that the code runs.

--------------
### References

Starting points for the methods the roadmap builds on:

* Aziz, K., & Settari, A. (1979). Petroleum Reservoir Simulation. Applied Science Publishers.
* Peaceman, D. W. (1978). Interpretation of well-block pressures in numerical reservoir simulation. SPE Journal, 18(3), 183–194.
* Oda, M. (1985). Permeability tensor for discontinuous rock masses. Géotechnique, 35(4), 483–495.
* Shapiro, S. A., Huenges, E., & Borm, G. (1997). Estimating the crust permeability from fluid-injection-induced seismic emission at the KTB site. Geophysical Journal International, 131(2), F15–F18.
* Maxwell, S. (2014). Microseismic Imaging of Hydraulic Fracturing. Society of Exploration Geophysicists.

The full, phase-specific reference lists live in the design documentation.

--------------
### Contributing
We welcome contributions to **FracFlow**. Development is phase-gated, so please open an issue to discuss features that belong to a later phase.

- **Fork this Repository** on GitHub, then clone it:
    ```bash
        git clone https://github.com/your-username/frac-flow.git
    ```
- **Create a Branch**:
    ```bash
        git checkout -b your-feature-branch
    ```
- **Make Changes** that follow the conventions above. Numerical features need a comparison against an analytical or independent reference.
- **Test Your Code**: run `just check`, `just test` and `just docs` before pushing.
- **Commit & Push**, then open a pull request against `main` describing the change and its purpose.

**Who can contribute?**
* **Geophysicists and reservoir engineers**: to validate and improve the physics and the verification criteria.
* **Python developers**: to improve performance, typing, tests and tooling.
* **Data scientists and ML engineers**: to refine sampling, sensitivity analysis and surrogate methods.

--------------
### Report Bugs
If you encounter any issues, please report them here: [Report Bugs](https://github.com/bgjx/frac-flow/issues). To help the maintainer address the problem efficiently, include:

- Your operating system and Python version (e.g., Ubuntu 24.04, Python 3.12)
- A detailed description of the bug, including steps to reproduce it and any error messages.
