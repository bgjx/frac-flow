# Decision log

Architecture and scientific decisions that refine or override the original project
brief. Each entry is referenced from the {doc}`specification` as `D-xxx`.

**Status values**: *Accepted* (binding), *Proposed* (to be confirmed by the user at the
start of the phase named), *Superseded by D-yyy*.

**Adding a decision**: append a new entry with the next number; never renumber or
delete. To change a decision, add a new entry and mark the old one *Superseded*. The
orchestrator owns this file; specialists propose entries in their design notes.

| ID | Title | Status | Owner |
| --- | --- | --- | --- |
| D-001 | Distribution `frac-flow`, import `fracflow` | Accepted | SE |
| D-002 | 2-D areal model with uniform thickness | Accepted | Geo |
| D-003 | Field array convention `(ny, nx)` | Accepted | SE + Geo |
| D-004 | Diagonal permeability tensor under TPFA | Accepted | Geo |
| D-005 | Geometric transmissibility separated from viscosity | Accepted | Geo + SE |
| D-006 | Oda-type equivalent-continuum fracture upscaling | Accepted | Geo |
| D-007 | Factorise once, reuse across time steps | Accepted | SE |
| D-008 | Exact discrete mass-balance diagnostic | Accepted | Geo |
| D-009 | Dirichlet boundaries through half-cell transmissibility | Accepted | Geo |
| D-010 | Point sources in Phase 2, Peaceman wells in Phase 4 | Accepted | Geo |
| D-011 | Well sign convention: injection positive | Accepted | Geo |
| D-012 | Injectivity reference pressure is explicit | Accepted | Geo |
| D-013 | Fracture azimuth convention | Accepted | Geo |
| D-014 | Randomness via `SeedSequence` lineage | Accepted | SE + DS |
| D-015 | Pydantic for configuration, frozen dataclasses for arrays | Accepted | SE |
| D-016 | Observed / interpreted / synthetic fracture representations | Accepted | Geo |
| D-017 | Microseismic constraint strength β | Accepted | Geo + DS |
| D-018 | Test layout and markers | Accepted | SE |
| D-019 | Non-exceedance percentile convention | Accepted | DS |
| D-020 | PostGIS stays optional and dormant | Accepted | SE |
| D-021 | Result storage, ensemble layout and provenance | Accepted | SE |
| D-022 | Sphinx docs layout, docs build in CI | Accepted | SE |
| D-023 | Local projected model coordinate frame | Accepted | Geo |
| D-024 | `fracflow.units` for unit conversion at boundaries | Accepted | SE |
| D-025 | One-way sub-package dependency direction | Accepted | SE |
| D-026 | Explicit exception hierarchy | Accepted | SE |
| D-027 | mypy (strict) added to the toolchain | Accepted | SE |
| D-028 | pre-commit mirrors `just check` | Accepted | SE |
| D-029 | Dependency trimming and extras | Accepted | SE |
| D-030 | Gaussian random fields for matrix heterogeneity | Accepted | Geo + DS |
| D-031 | Agent team and phase gates | Accepted | Orchestrator |
| D-032 | Phase 0 tooling details | Accepted | SE |
| D-033 | ML surrogate as a leaf layer and new Phase 6 | Accepted | Orchestrator + DS |
| D-034 | Surrogate models, baselines and Gaussian process first | Accepted | DS |
| D-035 | Leakage-safe splits grouped by realisation | Accepted | DS |
| D-036 | Surrogate artefacts, model card and speed benchmark | Accepted | DS + SE |
| D-037 | Inverse and microseismic ML are optional post-1.0 work | Accepted | DS + Geo |

---

## D-001 Distribution `frac-flow`, import `fracflow`

The repository is `bgjx/frac-flow`. The template's `init_project.py` takes a project
name and a package name, so Phase 0 ran `just init-project frac-flow fracflow` (the script
is removed afterwards, since the project is no longer a template). Both names were free on
PyPI at the time of writing (checked 2026-12-13).

## D-002 2-D areal model with uniform thickness

The brief defines a 2-D model but no thickness, which leaves cell volume, face area and
well rate units undefined. FracFlow models an areal layer of thickness {math}`h`:
{math}`V = \Delta x \Delta y h`, x-face area {math}`\Delta y h`, and rates are total
volumetric rates in m³/s. This keeps the units 3-D-consistent and makes the later move
to 3-D a grid change rather than a units change.

## D-003 Field array convention `(ny, nx)`

Shape `(ny, nx)`, C order, axis 0 = y increasing north, axis 1 = x increasing east,
linear index `k = j * nx + i`. This matches NumPy row-major layout, xarray `("y", "x")`,
GIS raster conventions and `imshow(..., origin="lower")`. The brief left this open; it
must be fixed before Phase 1.

## D-004 Diagonal permeability tensor under TPFA

TPFA is consistent only for K-orthogonal grids. On a Cartesian grid this means
permeability tensors diagonal in the grid axes. Off-diagonal components (from oblique
fractures in D-006) are computed and stored but dropped by the flux discretisation.
This is a documented approximation. MPFA or EDFM is the future remedy. The brief's
duplicated "isotropic"/"anisotropic" equations are replaced by a single tensor form.

## D-005 Geometric transmissibility separated from viscosity

{math}`T_{ij} = T^g_{ij} / \mu`. Geometry and permeability determine {math}`T^g`; fluid
properties scale it. This avoids re-assembly when only viscosity varies (common in
ensembles) and prepares for multiphase mobility.

## D-006 Oda-type equivalent-continuum fracture upscaling

The brief proposes rasterising fractures as high-permeability cells using
{math}`k_f = b^2/12`. Applied to whole cells, this overestimates permeability by
roughly {math}`\Delta x / b` (often {math}`10^4`–{math}`10^5`). The transmissivity-weighted
form
{math}`\mathbf{K} = k_m\mathbf{I} + (\Delta x\Delta y)^{-1}\sum_f (b_f^3/12)\,\ell_f\,\mathbf{t}_f\mathbf{t}_f^{\mathsf T}`
is dimensionally consistent, reduces to the classic parallel-set result
{math}`k_m + b^3/(12 s)` and is exact for a persistent fracture aligned with a grid axis.
Limitations (connectivity assumption, dropped off-diagonals, staircase effects) are
documented in the theory pages.

## D-007 Factorise once, reuse across time steps

With fixed {math}`\Delta t` and pressure-independent properties the system matrix is
constant. `scipy.sparse.linalg.splu` is called once per simulation and only
back-substitution runs per step. This typically gives an order-of-magnitude speed-up,
which matters most for ensembles.

## D-008 Exact discrete mass-balance diagnostic

Summing the discrete equations cancels internal fluxes, so storage change equals net
source minus boundary outflow exactly. The relative error (specification Section 6.3)
is therefore a strong test of assembly correctness, not just a sanity check.

The residual is pure floating-point round-off, and it scales as
{math}`\epsilon_{mach} \max|p| / \max|\Delta p|`, so it grows as {math}`\Delta t` shrinks.
A design-stage prototype (1-D TPFA/BE with Dirichlet inflow, {math}`p \approx 2\times10^7`
Pa) measured per-step errors of 3.4e-12, 3.6e-11 and 1.6e-9 for Δt = 10, 1 and 0.05 s.
These track that scale (3.8e-12, 3.9e-11 and 7.7e-10). The cumulative balance stayed at or
below 3.6e-10. A fixed 1e-10 threshold would therefore reject correct runs. Thresholds are
scaled by round-off as specified in Section 6.3.

## D-009 Dirichlet boundaries through half-cell transmissibility

Overwriting boundary-cell pressures breaks conservation and shifts the boundary location
by half a cell. A half-cell transmissibility to the boundary face is consistent with the
finite-volume flux, keeps the matrix SPD and lets boundary fluxes enter the mass balance.

## D-010 Point sources in Phase 2, Peaceman wells in Phase 4

The solver cannot be verified against line-source or injection tests without sources, so
rate-controlled single-cell sources move into Phase 2. Peaceman well index (anisotropic
equivalent radius) and BHP reporting remain in Phase 4.

## D-011 Well sign convention: injection positive

{math}`Q > 0` injection and {math}`Q < 0` production everywhere in the core and in stored
results. The analysis layer may provide positive production quantities, but only under
distinct names (for example `production_rate = -rate` for producers).

## D-012 Injectivity reference pressure is explicit

{math}`II = Q_{inj} / (p_{wf} - p_{ref})` depends strongly on the choice of
{math}`p_{ref}` (initial, average or local pressure). It is therefore a required argument,
and results record which reference was used.

## D-013 Fracture azimuth convention

Strike azimuth in degrees, clockwise from north (+y), axial in [0, 180). This is the
geological convention and fits rose diagrams. Tangent {math}`(\sin\theta, \cos\theta)` in
(x, y). Orientation statistics treat the data as axial (von Mises on doubled angles).

## D-014 Randomness via `SeedSequence` lineage

No global seeding (`np.random.seed`) anywhere. Public stochastic functions accept a
`numpy.random.Generator`. Ensembles derive per-realisation generators from
`SeedSequence(root).spawn(n)`, giving statistically independent, reproducible streams.
The root entropy and each spawn key are stored in provenance.

## D-015 Pydantic for configuration, frozen dataclasses for arrays

Pydantic v2 models (`frozen=True`, `extra="forbid"`, as in the template's `rocks.py`)
validate configuration and scalar domain objects and serialise to JSON. Fields are
`(ny, nx)` arrays held in frozen, slotted dataclasses that validate shape, dtype
(`float64`) and finiteness in `__post_init__` and mark arrays read-only.

## D-016 Observed / interpreted / synthetic fracture representations

Microseismic catalogs, interpreted corridors and synthetic fracture networks are separate
types. Converting from one to another is always an explicit function whose method and
parameters are recorded on the output. Plots render them in visually distinct styles.

## D-017 Microseismic constraint strength β

Fracture centres follow an inhomogeneous Poisson process with intensity
{math}`\propto \hat f(\mathbf{x})^{\beta}` derived from event density. β = 0 is the
unconstrained model, so "does microseismicity matter?" becomes a measurable ensemble
sensitivity instead of a binary modelling choice. This makes research question 5
testable.

## D-018 Test layout and markers

*Accepted at Phase 0.* Directories `tests/unit`, `tests/integration` (end-to-end
pipeline), `tests/numerical` (verification against references), `tests/regression`
(stored baselines) and `tests/fixtures`. Markers: `numerical`, `regression`, `slow`, and
`db` for tests that need PostGIS, with `--strict-markers` on. The template's
`integration` marker meant "needs external services", which conflicts with the brief's
meaning of integration tests, so it was renamed `db`. Tests run with
`--import-mode=importlib`, so test files in different directories may share a name
without `__init__.py` files.

## D-019 Non-exceedance percentile convention

The brief defines P90 as the 90th percentile. This is kept, but it is the opposite of the
SPE-PRMS exceedance convention, so the API, docstrings and plot labels state it
explicitly. The estimator (`numpy.percentile`, `method="linear"`) is fixed, and percentile
estimates carry bootstrap confidence intervals so readers can judge Monte Carlo error.

## D-020 PostGIS stays optional and dormant

*Accepted at Phase 0.* The template ships PostGIS (compose service, `db` extra, CI
service). FracFlow does not need a database until database-backed run management or
large real catalogs. The infrastructure is kept. CI runs the PostGIS service only in a
separate `db` job for `db`-marked tests, so the main test job needs no service.

## D-021 Result storage, ensemble layout and provenance

xarray `Dataset` with CF-style `units` attributes and NetCDF (`h5netcdf`) storage. Each
ensemble gets a manifest plus per-realisation folders. Every result carries the
provenance listed in specification Section 10.

## D-022 Sphinx docs layout, docs build in CI

The brief's `docs/index.md` and `docs/api/` are replaced by the template's Sphinx layout.
`docs/api/` is git-ignored by the template, and API pages live in `docs/reference/`.
Theory pages use MyST with `{math}` blocks. The template only builds docs on tags, so a
docs build (`-W`) is added to the PR CI to catch broken references early.

## D-023 Local projected model coordinate frame

The model works in a local Cartesian frame in metres. Real catalogs are transformed from
geographic or projected CRS (EPSG code recorded) with `pyproj` at the I/O boundary,
including any origin shift and rotation. The core never handles longitude and latitude.

## D-024 `fracflow.units` for unit conversion at boundaries

The core is SI-only. `fracflow.units` provides named constants (`DARCY`, `MILLIDARCY`,
`BAR`, `CENTIPOISE`, `DAY`, …) so users write `100 * MILLIDARCY`. No unit library
dependency (pint) is added unless that need is demonstrated.

## D-025 One-way sub-package dependency direction

`units/errors/random → grid → geology/fluids/wells → simulation → analysis/ensemble →
io/visualization`. Lower layers never import higher ones, and nothing in the core
imports `visualization`. Plotting libraries are imported inside `visualization` only.
This also fixes the brief's mis-indented `geology/` tree.

## D-026 Explicit exception hierarchy

`fracflow.errors` defines `FracFlowError` and specific subclasses (for example
`ConfigurationError(ValueError)`, `SolverError(RuntimeError)`,
`MassBalanceError(SolverError)`). Numerical failures always raise and never return NaN
fields silently.

## D-027 mypy (strict) added to the toolchain

The brief requires mypy, which the template lacks. It is added to the dev group,
configured in `pyproject.toml` (strict for `src/fracflow`, Pydantic plugin), and run by
`just check` and CI.

## D-028 pre-commit mirrors `just check`

`.pre-commit-config.yaml` runs ruff lint and format, end-of-file and whitespace hooks,
and large-file checks. It is optional; `just check` and CI remain the source of truth.

## D-029 Dependency trimming and extras

*Accepted at Phase 0.* "No unnecessary dependencies":

- **Core**: numpy, scipy, pandas, xarray, pydantic, matplotlib.
- **Extras** (as shipped): `io` (h5netcdf), `geo` (pyproj, shapely, geopandas, for real
  catalogs), `viz` (plotly), `notebook` (ipywidgets, plotly), `db` (template). Further
  extras are added with their phase: `sensitivity` (SALib) and `ml` (scikit-learn, Phase 6,
  D-033).
- **Dropped**: `seismic` (ObsPy can return later for QuakeML import), `raster`, the
  `cartopy` part of `viz`, and the core dependencies `pyproj`, `shapely`, `geopandas`
  and `tqdm`.
- **Dev group**: pytest, pytest-cov, hypothesis, ruff, mypy, pandas-stubs, scipy-stubs,
  pre-commit, jupyterlab, ipykernel and the docs group. `nbmake` is added with the
  notebooks in Phase 7.

## D-030 Gaussian random fields for matrix heterogeneity

Heterogeneous matrix properties come from stationary Gaussian random fields (spectral/FFT
method, exponential or Gaussian covariance, correlation lengths in x and y) for
{math}`\log_{10} k`. Porosity is correlated through a documented transform. Implemented
with NumPy only, reproducible from a `Generator`. Sequential Gaussian simulation and
conditioning to well data are future work.

## D-031 Agent team and phase gates

Development uses four Copilot custom agents (`.github/agents/`): the **FracFlow
Orchestrator** routes work; the **Computational Geophysicist** owns physics, numerics
and verification criteria; the **Software Engineer** owns implementation and quality
gates; the **Data Scientist** owns statistics, UQ and ML. Each phase ends with a phase
report and explicit user approval before the next phase starts. Scientific design notes
live in `docs/design/notes/`.

## D-032 Phase 0 tooling details

Choices made while delivering Phase 0, none of which change the scientific design:

- **Starting version `0.1.0`**, one minor version per completed phase until `1.0.0`.
- **Typed package**: `py.typed` ships, mypy runs strict on `src/fracflow` with the
  pydantic plugin, and `pandas-stubs` and `scipy-stubs` are in the dev group so strict
  mode works with the scientific stack.
- **Architecture test**: `tests/unit/test_architecture.py` parses imports and enforces the
  layering of D-025, so a violation fails CI rather than review.
- **`fracflow.config`** (project paths) sits in the lowest layer and is for scripts and
  notebooks only; library functions take explicit paths.
- **Sphinx**: unlinkable `np.*` annotation strings are exempted from nitpicky mode,
  because Sphinx cannot link them inside unions. Signatures still render readably.
- **Template scripts removed**: `scripts/init_project.py` and the `init-project` recipe.

## D-033 ML surrogate as a leaf layer and new Phase 6

*Accepted (specification v1.2).* The original brief omitted machine learning; the
addendum adds a simulation-driven surrogate as a first-release deliverable. Reasons for
the placement:

- It needs a verified solver and reproducible ensembles, so it cannot precede Phase 5.
- It must precede the notebooks and the release, so notebook 08 and the model card
  ship in `v1.0.0`.

Consequences: the roadmap becomes Phase 6 ML surrogate, Phase 7 Jupyter application,
Phase 8 documentation and release (`1.0.0`), and an optional Phase 9 for research
extensions. `fracflow.ml` joins `io` and `visualization` as a leaf layer (D-025): it may
import `ensemble`, `analysis` and `io`, and nothing below it imports it, so the physics
runs without scikit-learn. Its section number is 17 so earlier references stay valid.
The addendum's own package tree, milestone numbering and Pydantic remarks are not
adopted, because the specification already fixes them (D-015, D-025).

## D-034 Surrogate models, baselines and Gaussian process first

Targets are scalar and precisely defined, with positive multi-decade quantities modelled
in log space. Models in order: constant predictor, ridge, random forest, histogram
gradient boosting, Gaussian process (Matérn, ARD) as the primary small-data model for its
predictive variance. Only scikit-learn is used (the `ml` extra). XGBoost, PyTorch and any
deep model require a new decision entry with a measured gap the baselines cannot close.
Field-valued surrogates are post-1.0.

## D-035 Leakage-safe splits grouped by realisation

All splitting is by realisation id and seeded from the `SeedSequence` lineage (D-014).
Preprocessing is fitted inside a pipeline on training data only. The test set is used
once per reported result, and a parameter-space hold-out is evaluated separately. Metrics
are never reported on data used for model selection. Acceptance criteria per target are
written down before the test evaluation.

## D-036 Surrogate artefacts, model card and speed benchmark

Artefacts live in `models/<surrogate_id>/` with a unit-tagged feature/target schema,
split ids, source ensemble id and manifest hash, package versions, evaluation report and
a model card. Speed claims report ensemble-generation, training and inference cost and a
break-even query count on a stated machine. Because 2-D runs are cheap, a surrogate is
declared useful only for a named repeated-query use case; otherwise the report states
that it is not justified.

## D-037 Inverse and microseismic ML are optional post-1.0 work

Inverse parameter estimation (twin experiments, regularised optimisation, then ES-MDA
or MCMC) and clustering of synthetic microseismic events are Phase 9 extensions. Each
needs its own approval and design note, reports non-uniqueness and identifiability, and
is evaluated against known synthetic truth. They never gate `v1.0.0`.
