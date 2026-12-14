# FracFlow specification (v1.2)

**Microseismic-constrained fracture reservoir ensemble modelling**

| Item | Value |
| --- | --- |
| Project type | Scientific Python package |
| Status | Phase 0 (foundation) delivered; Phase 1 awaits approval |
| Distribution / import name | `frac-flow` / `fracflow` (D-001) |
| Primary interface | Python API, orchestrated from Jupyter notebooks |
| Domain | Reservoir engineering, computational geoscience, numerical simulation, uncertainty quantification |
| Tagline | Computational modelling and uncertainty quantification for fractured reservoirs |

This is the refined version of the original project brief. Every change to the brief
is recorded with its rationale in the {doc}`decisions` log and referenced inline as
`D-xxx`. When this document and the code disagree, the code is wrong or this document
must be updated through a new decision.

Version 1.2 adds the machine-learning surrogate workflow (Section 17, Phase 6) after the
ML addendum to the design brief; see D-033 to D-037.

---

## 1. Project overview

### 1.1 Vision

FracFlow is a modular scientific Python package for constructing, simulating and
analysing fracture-dominated subsurface reservoirs. It investigates how geological
heterogeneity, fracture-network characteristics and uncertain hydraulic properties
control pressure distribution, injectivity, production and well interference.

The first application is a **naturally fractured geothermal reservoir** (synthetic);
the framework is designed to extend to naturally fractured hydrocarbon reservoirs.

FracFlow combines geological reservoir representation, microseismic-informed fracture
characterisation, finite-volume pressure simulation, matrix-fracture interaction, well
modelling, stochastic sampling, ensemble uncertainty quantification and interactive
scientific visualisation.

### 1.2 Scientific motivation

Hydraulic behaviour of fractured reservoirs is controlled by fracture orientation,
connectivity, aperture, density and spatial distribution, by matrix permeability and
porosity, by fluid properties and by operating conditions, all of which are uncertain.

Microseismic hypocentres are spatial evidence of deformation and potentially activated
fractures. They are **not** direct measurements of fracture geometry or permeability,
so FracFlow uses them only as probabilistic, explicitly parameterised soft constraints
(Section 3.8).

### 1.3 Research questions

Primary: *How do uncertainties in fracture-network geometry and hydraulic properties
influence pressure propagation, well injectivity and production performance in a
fractured reservoir?*

Secondary:

1. How does fracture connectivity affect pressure communication between injector and producer?
2. How does fracture permeability uncertainty influence the reservoir pressure distribution?
3. How sensitive are production and injectivity to fracture density and orientation?
4. How much do alternative geological realisations contribute to forecast uncertainty?
5. Can microseismic spatial distributions act as soft constraints on fracture-network
   realisations, and how much does the constraint strength change the forecast? (D-017)
6. How accurately, and within what applicability domain, can a machine-learning
   surrogate reproduce the verified simulator on held-out realisations, and is it fast
   enough to pay back its training cost for repeated-query workflows? (D-033)

### 1.4 Target users

Reservoir and geothermal engineers, computational geoscientists, geophysicists,
scientific software developers and researchers working on fractured porous media.

---

## 2. Objectives

### 2.1 Primary objectives

1. A reusable Python framework for constructing synthetic fractured reservoirs.
2. A verified cell-centred finite-volume pressure solver.
3. Matrix and fracture hydraulic property representation.
4. Configurable injection and production wells.
5. Alternative geological and hydraulic realisations.
6. Monte Carlo and Latin hypercube ensemble experiments.
7. Uncertainty quantification of pressure and well performance.
8. Interactive Jupyter workflows on top of the library.
9. Software engineering practices suitable for a maintainable scientific application.
10. A leakage-safe, benchmarked machine-learning surrogate of the verified simulator
    with an explicit applicability domain (Section 17, D-033).

### 2.2 Secondary objectives

Reproducible configurations, standard data structures, serialisation of configurations
and results with provenance, automated numerical verification, publication-quality
figures, and an architecture ready for 3-D and multiphase extensions.

### 2.3 Non-goals for the first release

A commercial-grade simulator, an unconstrained ML model that replaces the physics
solver, deep learning without a demonstrated benefit over simpler models, black-oil PVT, multiphase or compositional flow, thermal
simulation, reactive transport, geomechanical coupling, a fully resolved DFN flow
solver, production-grade history matching and commercial simulator compatibility.

---

## 3. Scientific scope and mathematical formulation

### 3.1 Initial reservoir model

Two-dimensional **areal** model of a layer with uniform thickness {math}`h` (D-002):
single-phase, slightly compressible, isothermal fluid; Darcy flow; constant viscosity;
pressure-independent porosity; no capillarity; no gravity (horizontal layer). Fractures
are vertical and fully penetrate the layer.

### 3.2 Governing equation

```{math}
\phi\, c_t\, \frac{\partial p}{\partial t}
  - \nabla \cdot \left( \frac{\mathbf{K}}{\mu} \nabla p \right) = q
```

| Symbol | Meaning | SI unit |
| --- | --- | --- |
| {math}`\phi` | porosity | – |
| {math}`c_t` | total (rock + fluid) compressibility | Pa⁻¹ |
| {math}`p` | pressure | Pa |
| {math}`t` | time | s |
| {math}`\mathbf{K}` | permeability tensor, diagonal in grid axes for TPFA (D-004) | m² |
| {math}`\mu` | dynamic viscosity | Pa·s |
| {math}`q` | volumetric source per unit bulk volume, {math}`q = Q / V` | s⁻¹ |
| {math}`Q` | well volumetric rate, **positive for injection** (D-011) | m³/s |
| {math}`h` | layer thickness | m |

The hydraulic diffusivity {math}`\eta = k / (\phi \mu c_t)` (m²/s) sets the pressure
diffusion length {math}`\sqrt{\eta t}` and is the link to microseismic triggering-front
analysis (Section 3.8).

The core works exclusively in SI units. Conversions from field units (mD, bar, cP,
day) exist only at the input boundary in `fracflow.units` (D-024).

### 3.3 Discretisation

Cell-centred finite volume with two-point flux approximation (TPFA) and backward Euler.
For cell {math}`i` with bulk volume {math}`V_i = \Delta x\, \Delta y\, h`:

```{math}
\frac{\phi_i c_t V_i}{\Delta t}\left(p_i^{n+1} - p_i^{n}\right)
  + \sum_{j \in \mathcal{N}(i)} T_{ij}\left(p_i^{n+1} - p_j^{n+1}\right)
  + \sum_{b \in \mathcal{B}(i)} T_{ib}\left(p_i^{n+1} - p_b\right)
  = Q_i
```

Transmissibility is stored in two parts so that viscosity changes do not require
re-assembling geometry (D-005):

```{math}
T_{ij} = \frac{T^{g}_{ij}}{\mu}, \qquad
T^{g}_{ij} = \frac{A_{ij}}{d_i / k_i + d_j / k_j}
```

with {math}`A_{ij}` the face area ({math}`\Delta y\, h` for x-faces, {math}`\Delta x\,
h` for y-faces), {math}`d` the centre-to-face distance and {math}`k` the permeability
component normal to the face. The harmonic (series-resistance) form is mandatory for
heterogeneous fields.

The resulting system {math}`\mathbf{A}\,\mathbf{p}^{n+1} = \mathbf{b}` is symmetric
positive definite and an M-matrix. It is assembled vectorised in SciPy sparse format.
With fixed {math}`\Delta t` and pressure-independent properties {math}`\mathbf{A}` is
constant, so it is factorised once and reused for every step (D-007).

### 3.4 Boundary conditions

1. **No-flow** (default): boundary faces contribute nothing.
2. **Fixed pressure (Dirichlet)** on a boundary side: implemented as a half-cell
   transmissibility {math}`T_{ib} = A / (\mu\, d_i / k_i)` to the boundary face, never by
   overwriting cell pressures, so mass balance stays exact (D-009).

### 3.5 Wells

Sign convention (D-011): {math}`Q > 0` injects, {math}`Q < 0` produces, in the core and in
all stored results. The analysis layer may expose positive "production rate" quantities
under explicitly different names.

- **Phase 2**: rate-controlled point sources in a single cell (needed for verification).
- **Phase 4**: Peaceman well index and bottom-hole pressure output (D-010):

```{math}
Q = \frac{WI}{\mu}\left(p_{wf} - p_{cell}\right), \qquad
WI = \frac{2\pi \sqrt{k_x k_y}\, h}{\ln(r_o / r_w) + s}
```

```{math}
r_o = 0.28\,
  \frac{\left[\left(k_y/k_x\right)^{1/2}\Delta x^2 + \left(k_x/k_y\right)^{1/2}\Delta y^2\right]^{1/2}}
       {\left(k_y/k_x\right)^{1/4} + \left(k_x/k_y\right)^{1/4}}
```

which reduces to {math}`r_o \approx 0.198\,\Delta x` for isotropic square cells.
BHP-controlled wells are a later extension.

### 3.6 Fracture representation

**Orientation convention** (D-013): fracture strike is an azimuth in degrees, clockwise
from north (+y), axial in {math}`[0, 180)`. Unit tangent
{math}`\mathbf{t} = (\sin\theta, \cos\theta)`.

A fracture is a line segment (centre, length, azimuth, hydraulic aperture, optional
family). Three representations are explicitly distinguished (D-016):

1. **Observed seismicity** (`MicroseismicCatalog`): measured data with uncertainty.
2. **Interpreted fracture corridors**: interpretations with recorded method and parameters.
3. **Synthetic fracture networks**: stochastic geometries generated from statistics.

**Equivalent continuum (Phase 3)**. Fracture influence is upscaled to cell permeability
with an Oda-type, transmissivity-weighted tensor (D-006):

```{math}
\mathbf{K}_{cell} = k_m \mathbf{I}
  + \frac{1}{\Delta x\, \Delta y} \sum_{f} \frac{b_f^{3}}{12}\, \ell_{f,cell}\,
    \mathbf{t}_f \mathbf{t}_f^{\mathsf{T}}
```

where {math}`\ell_{f,cell}` is the length of fracture {math}`f` inside the cell, computed
by exact segment-rectangle clipping. Assigning {math}`b^2/12` to whole cells is
**forbidden**: it overestimates permeability by a factor of order {math}`\Delta x / b`.

Documented limitations: TPFA uses only {math}`K_{xx}, K_{yy}`; off-diagonal terms from
oblique fractures are dropped (D-004). Oda's tensor assumes fractures are hydraulically
connected within and across cells and overestimates permeability of poorly connected
networks. Rasterised fractures are not a resolved DFN. Embedded discrete fractures
(EDFM) are the planned remedy.

### 3.7 Fracture hydraulic properties

Parallel-plate cubic law: intrinsic permeability {math}`k_f = b^2/12`, transmissivity
per unit height {math}`b^3/12` (m³). The code distinguishes hydraulic aperture {math}`b`
from mechanical aperture and from equivalent cell permeability. The cubic law is valid
for smooth, laminar, open fractures. Any roughness correction (for example the
Barton–Bandis JRC relation) is optional, empirical and labelled as such.

### 3.8 Microseismic constraints

Catalog schema: event id, x, y (projected metres, local model frame, D-023), optional
depth, origin time (UTC), magnitude with type, optional location uncertainty (std. dev.
or covariance in m).

Transformations, each an explicit, parameterised, provenance-recording function:

- Catalog QC: magnitude of completeness, location-uncertainty filtering.
- Spatial intensity: kernel density with bandwidth selection and optional
  location-uncertainty broadening.
- Clustering and lineament/corridor interpretation (DBSCAN/HDBSCAN, PCA or RANSAC line
  fits with bootstrap uncertainty).
- Source size from moment magnitude with an assumed stress drop
  ({math}`r = (7 M_0 / 16 \Delta\sigma)^{1/3}`), giving a fracture-length prior range.
- Triggering-front analysis {math}`r = \sqrt{4 \pi D t}` (Shapiro et al.) giving an
  apparent diffusivity to compare with model {math}`\eta`. This is a consistency check,
  not an inversion.
- **Constrained fracture generation** (D-017): fracture centres from an inhomogeneous
  Poisson process with intensity
  {math}`\lambda(\mathbf{x}) \propto \hat{f}(\mathbf{x})^{\beta}`, where
  {math}`\hat{f}` is the normalised event density and {math}`\beta \ge 0` is the
  constraint strength. {math}`\beta = 0` recovers the unconstrained model, so the
  constraint strength is itself an uncertain parameter in ensembles.

Event locations are never interpreted as fracture surfaces directly.

---

## 4. Software architecture

### 4.1 Principles

Modular sub-packages with a one-way dependency direction (D-025); domain models
separated from algorithms; simulation separated from visualisation; typed interfaces;
immutable configuration; reproducible randomness; SI units; tests and documentation
written with each feature. Notebooks never contain solver or model logic.

### 4.2 Repository structure

The template layout is kept, with the package at `src/fracflow`. Phase 0 creates every
sub-package as a documented skeleton; modules inside them are added only when the phase
that needs them starts.

```text
src/fracflow/
├── __init__.py          # version, top-level convenience imports only
├── config.py            # project paths for scripts/notebooks (template); not used by core
├── units.py             # SI constants and field-unit conversions (D-024)
├── errors.py            # explicit exception hierarchy (D-026)
├── random.py            # Generator / SeedSequence helpers (D-014)
├── grid/                # cartesian.py, geometry.py, transmissibility.py
├── geology/             # reservoir.py, properties.py (random fields), fractures.py,
│                        # generators.py, upscaling.py, microseismic.py
├── fluids/              # fluid.py
├── wells/               # well.py, controls.py, productivity.py
├── simulation/          # state.py, assembly.py, boundary.py, solver.py, timestep.py,
│                        # results.py, diagnostics.py
├── ensemble/            # parameters.py, sampling.py, realizations.py, execution.py,
│                        # statistics.py
├── analysis/            # pressure.py, injectivity.py, production.py, sensitivity.py,
│                        # connectivity.py
├── ml/                  # dataset.py, features.py, splits.py, models.py, training.py,
│                        # evaluation.py, domain.py, artifacts.py (Phase 6, D-033)
├── visualization/       # reservoir.py, fractures.py, pressure.py, ensemble.py
└── io/                  # catalog.py, configuration.py, results.py, provenance.py

tests/
├── unit/  integration/  numerical/  regression/  fixtures/   (D-018)

docs/                    # Sphinx (Furo, MyST); see D-022
├── design/              # this specification, decision log, scientific design notes
├── theory/              # governing equations, discretisation, verification report
├── tutorials/           # rendered notebooks (Phase 7)
└── reference/           # API pages, one per sub-package (template convention)

notebooks/               # 01_…08_ (Phase 7), orchestration only
models/                  # trained surrogate artefacts and model cards (D-036)
configs/                 # JSON experiment configurations
benchmarks/              # performance scripts (not part of the test suite)
```

### 4.3 Dependency direction (D-025)

```text
units, errors, random
        ↓
      grid
        ↓
geology, fluids, wells
        ↓
    simulation
        ↓
analysis, ensemble
        ↓
io, visualization, ml   (leaf layers; nothing in the core imports them)
```

`ml` is a leaf layer (D-033). It consumes `ensemble`, `analysis` and `io`, and the
solver, ensemble and analysis code never import it, so the physics works without
scikit-learn installed.

---

## 5. Core domain models

Pydantic v2 (`frozen=True`, `extra="forbid"`, as in the template's `rocks.py`) for
configuration and scalar domain objects. Frozen dataclasses holding read-only,
C-contiguous `float64` NumPy arrays for fields (D-015). Large arrays are never stored in
Pydantic models.

**Array convention (D-003)**: every cell field has shape `(ny, nx)`, axis 0 = y
(south→north), axis 1 = x (west→east), C order. Linear cell index
`k = j * nx + i`. Cell centres `x_i = x0 + (i + 0.5) Δx`, `y_j = y0 + (j + 0.5) Δy`.
xarray dims are `("y", "x")` (and `("time", "y", "x")`). Plot with `origin="lower"`.

| Model | Content |
| --- | --- |
| `CartesianGrid2D` | `nx, ny, dx, dy, thickness, origin`; derived centres, cell volumes, face areas, neighbour connections (face lists) |
| `Reservoir` | id, grid, porosity `(ny, nx)`, permeability `kx, ky` `(ny, nx)`, initial pressure `(ny, nx)`, fracture network, metadata |
| `Fracture` / `FractureNetwork` | id, centre, length, azimuth, hydraulic aperture, family; network as struct-of-arrays |
| `Fluid` | viscosity, compressibility, reference density, reference pressure (constant properties) |
| `Well` | id, location (x, y → cell), type, rate control, radius, skin, optional WI override |
| `SimulationConfig` | duration, Δt, output times, boundary conditions, solver options |
| `SimulationState` | pressure, time, step index, well state |
| `SimulationResult` | pressure snapshots, times, well rates/pressures, cumulative volumes, solver and mass-balance diagnostics, provenance |

Compressibility belongs to the rock-fluid system: `c_t = c_rock + c_fluid` is computed
explicitly, never hidden inside `Fluid`.

---

## 6. Numerical simulation engine

### 6.1 Solver sequence

Grid geometry → face connectivity → geometric transmissibility → accumulation diagonal
→ flux assembly → boundary terms → sources → sparse matrix → factorise once → step loop
(right-hand side update, solve, diagnostics, output at requested times).

Direct sparse solve (`splu`) first; CG with optional AMG preconditioning later.

### 6.2 Time stepping

Fixed-step backward Euler; output times decoupled from Δt (outputs must fall on step
boundaries or the config is rejected). Adaptive stepping and nonlinear iteration are
future work.

### 6.3 Diagnostics (every step)

Linear solver status, relative residual {math}`\|\mathbf{A}\mathbf{p} - \mathbf{b}\| /
\|\mathbf{b}\|`, Δt, step index, min/max pressure, injected and produced volumes,
storage change, boundary flux and mass-balance error (D-008):

```{math}
\varepsilon_{mb} =
  \frac{\left| \sum_i \phi_i c_t V_i \left(p_i^{n+1} - p_i^{n}\right)
        - \Delta t \left( \sum_i Q_i - \sum_b F_b \right) \right|}
       {\max\left(\Delta t \sum_i |Q_i|,\ \sum_i \phi_i c_t V_i \left|p_i^{n+1} - p_i^n\right|,\ \text{tiny}\right)}
```

where {math}`F_b` is the outward flux through Dirichlet faces. For this linear scheme the
identity is exact in exact arithmetic, so the measured error is pure round-off. That
round-off grows as {math}`\Delta t` shrinks, because {math}`\Delta p` is computed from
pressures of order {math}`10^7` Pa. The per-step check is therefore scaled by
{math}`s_n = \epsilon_{mach} \max|p^{n+1}| / \max|p^{n+1} - p^n|`, and
`MassBalanceError` is raised when
{math}`\varepsilon_{mb} > \max(C\, s_n,\ \mathrm{tol}_{mb})` (defaults {math}`C = 100`,
{math}`\mathrm{tol}_{mb} = 10^{-8}`, both configurable). A cumulative balance over the
whole run is also reported. Assembly bugs give errors of order {math}`10^{-3}`–{math}`1`,
far above either bound (D-008). Non-finite pressures or a failed factorisation also raise
`fracflow.errors` exceptions; nothing is returned silently.

### 6.4 Numerical verification

Each item becomes a test in `tests/numerical/` with the tolerance and its justification
in the test docstring.

| # | Test | Reference | Pass criterion |
| --- | --- | --- | --- |
| 1 | Equilibrium | uniform p₀, no wells, no-flow | p = p₀ to round-off |
| 2 | 1-D diffusion | {math}`p = p_0 + (p_b - p_0)\,\mathrm{erfc}\!\left(x / 2\sqrt{\eta t}\right)` | L2 error within stated tolerance; far boundary unaffected |
| 3 | Spatial convergence | test 2 on refined grids | observed order ≈ 2 |
| 4 | Temporal convergence | test 2 with refined Δt | observed order ≈ 1 |
| 5 | Line-source injection/production | {math}`\Delta p = \frac{Q \mu}{4\pi k h} E_1\!\left(\frac{r^2}{4 \eta t}\right)` | agreement at cells several Δx from the well, before boundary effects |
| 6 | Mass conservation | Section 6.3 | per-step {math}`\varepsilon_{mb} \le 100\, s_n`; cumulative balance at round-off |
| 7 | Discrete maximum principle | no sources | p stays within initial bounds |
| 8 | Symmetry | symmetric configuration | symmetric pressure field |
| 9 | Heterogeneous layered medium | series/parallel effective permeability | steady flux matches harmonic/arithmetic means |
| 10 | Fracture sensitivity | Phase 3 | monotonic response to aperture; single-fracture Oda tensor value |
| 11 | Peaceman well block | Phase 4 | p_wf consistent with fine-grid / analytical radial solution |
| 12 | Stability in Δt | large Δt | bounded, monotone solutions (BE is unconditionally stable) |

Passing execution is never evidence of correctness; only these comparisons are.

---

## 7. Ensemble modelling and uncertainty quantification

### 7.1 Uncertain parameters

Each parameter has a documented distribution, physical bounds and a short
justification. Defaults for the geothermal demonstration (synthetic, crystalline host):

| Parameter | Distribution (default) | Notes |
| --- | --- | --- |
| Matrix permeability | log10-normal or log-uniform | sampled in log space |
| Matrix porosity | truncated normal / beta | bounded in (0, 1) |
| Fracture hydraulic aperture | log-normal | drives {math}`b^3` |
| Fracture intensity P21 | uniform / log-uniform | m⁻¹ |
| Orientation (mean azimuth, concentration) | von Mises on doubled angles | axial data |
| Length exponent / scale | truncated power law | 2-D exponent typically 1.5–3.5 |
| Viscosity, compressibility | uniform within physical range | |
| Microseismic constraint strength β | uniform [0, β_max] | D-017 |

### 7.2 Sampling

Monte Carlo and Latin hypercube via `scipy.stats.qmc.LatinHypercube` (no new
dependency), transformed through `scipy.stats` inverse CDFs. All randomness derives from
a single `numpy.random.SeedSequence`; each realisation gets a spawned child whose
entropy and spawn key are stored (D-014). Correlated inputs (Iman–Conover) are a later
extension.

### 7.3 Realisation management

Realisation id, parameter values, seed lineage, status (`pending | succeeded | failed`),
failure reason, result path, timings and package version. Large arrays are stored on
disk, not in the realisation record (D-021).

### 7.4 Execution

Sequential first; failures are captured per realisation and never abort the ensemble
silently. Process-pool execution, progress reporting and checkpoint/restart follow.

### 7.5 Statistics and percentile convention (D-019)

FracFlow uses **non-exceedance** percentiles: `P90` is the 90th percentile of the
outcome distribution (90 % of realisations are less than or equal to it). This is the
**opposite** of the SPE-PRMS exceedance convention, where P90 is the low case. The API
names this explicitly, and plots label it. The percentile estimator
(`numpy.percentile`, `method="linear"`) is documented, and Monte Carlo sampling
uncertainty of each percentile is reported with bootstrap confidence intervals.

Outputs: mean, median, standard deviation, percentile envelopes over time, P10/P50/P90
of injectivity, cumulative production and breakthrough-related pressure metrics.

### 7.6 Sensitivity analysis

First release: scatter plots, Spearman rank correlation, partial rank correlation
(PRCC). Later: Morris screening, Sobol indices (with the required Saltelli design, as an
optional `SALib` extra), distance-based GSA, and surrogate-based indices (these need the
Phase 6 surrogate, Section 17).

---

## 8. Analysis and decision support

- **Pressure**: maps, evolution, interference (pressure change at an observation
  location caused by another well), depletion and build-up.
- **Injectivity**: {math}`II = Q_{inj} / (p_{wf} - p_{ref})` in m³/(s·Pa), with
  {math}`p_{ref}` an explicit argument (initial pressure or average reservoir pressure),
  never implied (D-012).
- **Production**: rates, cumulative volumes, drawdown, realisation variability.
- **Fractures**: P20, P21, orientation rose, spatial density, intersection graph,
  percolation parameter and injector-producer connectivity (union-find on the
  intersection graph), and equivalent permeability contribution.

---

## 9. Jupyter application (Phase 7)

JupyterLab, ipywidgets, Plotly, Matplotlib, pandas, xarray. Notebooks only import
`fracflow`; executed top to bottom in CI.

| Notebook | Purpose |
| --- | --- |
| 01 Reservoir construction | grid, porosity/permeability (random fields), initial pressure |
| 02 Fracture network | families, statistics, traces, rose, intensity, Oda permeability |
| 03 Pressure simulation | wells, schedule, pressure animation, diagnostics, mass balance |
| 04 Well performance | rates, BHP, injectivity, cumulative volumes, interference |
| 05 Ensemble generation | distributions, sampling design, realisations, execution |
| 06 Uncertainty analysis | percentile envelopes (convention stated), sensitivity |
| 07 Microseismic constraints | catalog QC, density, corridors, β-constrained realisations vs unconstrained |
| 08 Surrogate modelling | dataset from an ensemble, baselines vs models, held-out evaluation, speed benchmark, applicability domain (Section 17) |

All inferred features are visually distinct from observations (different layers,
legends and labels).

---

## 10. Data management and I/O (D-021)

- **Inputs**: CSV catalogs, NumPy arrays, JSON configuration (Pydantic
  `model_dump_json` / `model_validate_json`).
- **Outputs**: xarray `Dataset` with CF-style `units` attributes, saved as NetCDF
  (`h5netcdf` engine); CSV well summaries; JSON metadata.
- **Ensemble layout**: `results/ensembles/<ensemble_id>/manifest.csv` plus
  `realizations/<id>/{config.json, result.nc}`.
- **Provenance** on every result: package version, git commit when available, SHA-256
  of the canonical configuration JSON, seed entropy and spawn key, UTC ISO-8601
  timestamp, NumPy/SciPy versions, solver settings, realisation id.
- **Surrogate artefacts** (Phase 6, D-036): `models/<surrogate_id>/` holds the fitted
  pipeline, a JSON feature/target schema with units, the training, validation and test
  realisation ids, the source ensemble id and manifest hash, package versions, the
  evaluation report and a model card. Checkpoints are git-ignored.
- **Database**: the template's PostGIS stack stays optional and dormant until
  database-backed simulation management is needed (D-020).

---

## 11. Software engineering standards

Inherited from the computational-geophysics template and extended:

- Python 3.11–3.13, src layout, `pyproject.toml`, Hatchling, `uv`, `just` task runner.
- Ruff lint (template rule set) and format; NumPy docstrings enforced (`D` rules);
  doctests run with the suite.
- **mypy** added (D-027), strict for `src/fracflow`, with the Pydantic plugin.
- pytest with coverage; test markers and layout per D-018; Hypothesis for property-based
  invariants.
- Sphinx (Furo, MyST, autodoc, intersphinx, nitpicky, `-W`); math via MyST `{math}`.
- `.pre-commit-config.yaml` mirrors `just check` (optional convenience; D-028).
- CI: lint, format, mypy, unit/integration/numerical tests on 3.11–3.13, docs build on
  every PR (D-022); notebooks executed in CI from Phase 7.
- Releases: `just bump`, release notes in `docs/release.rst`, `v*` tags publish docs.

---

## 12. Development roadmap

Each phase ends with a phase report and **explicit user approval** before the next phase
starts (D-031). Inside a phase, work proceeds in the smallest verifiable increments.

### Phase 0: Project foundation

Rename via `just init-project frac-flow fracflow` and `uv lock`; remove template example
modules (`rocks`, `matrices`) and their tests; trim dependencies and extras (D-029); add
mypy, pre-commit, Hypothesis; markers and test directories (D-018); CI with mypy and docs
build; README and docs rewritten for FracFlow; `units.py`, `errors.py`, `random.py` with
tests; every sub-package created as a documented skeleton with a reference page; an
architecture test for the layering (D-025).
*Accept*: package installs, imports work, `just check`, mypy, tests and docs pass in CI.
*Status*: delivered (see the Phase 0 report and D-032).

### Phase 1: Geological domain and grid

`CartesianGrid2D`, geometry and connectivity, `Reservoir`, porosity/permeability fields
including Gaussian random fields (D-030), initial pressure, `Fracture`/`FractureNetwork`
model and stochastic generator (Poisson centres, von Mises azimuths, power-law lengths),
basic static plots.
*Accept*: geometry identities (sum of volumes, face counts) hold; field shapes match the
grid; invalid properties rejected; fracture networks bit-reproducible from seeds.

### Phase 2: Numerical solver

Geometric transmissibility, accumulation, vectorised assembly, boundary conditions,
rate-controlled point sources, backward Euler with factorisation reuse, diagnostics,
`SimulationResult` with provenance.
*Accept*: verification tests 1–9 and 12 pass with documented tolerances; mass balance
reported every step; failures raise explicit errors; verification report page written.

### Phase 3: Fracture-influenced flow

Segment-cell clipping, Oda-type equivalent permeability, matrix-fracture contrast,
connectivity analysis, fracture sensitivity experiments.
*Accept*: test 10 passes; homogeneous and no-flow baselines unchanged; limitations
documented in theory pages.

### Phase 4: Wells and engineering analysis

Peaceman WI, BHP output, injectivity, production and interference analysis, cumulative
volumes.
*Accept*: test 11 passes; sign conventions consistent end to end; well volumes close the
mass balance.

### Phase 5: Ensemble modelling

Parameter/distribution models, MC and LHS, realisation records, sequential execution
with failure capture, statistics with bootstrap intervals, Spearman/PRCC sensitivity,
NetCDF ensemble storage.
*Accept*: reproducible sampling; every output traceable to inputs and seeds; failed
realisations handled; percentile functions tested against known distributions.

### Phase 6: Machine-learning surrogate

Needs a verified solver (Phases 2 to 4) and reproducible ensembles (Phase 5), and sits
before the notebooks so they can demonstrate it. Full design in Section 17 (D-033 to
D-037): `ml` leaf sub-package and `ml` extra, `SurrogateDataset` from an ensemble,
realisation-grouped splits, baselines (constant, ridge, random forest, gradient boosting,
Gaussian process), tuning on the training set only, held-out evaluation, calibrated
prediction intervals, applicability-domain flags, solver-versus-surrogate speed
benchmark with break-even analysis, artefact persistence with a model card, and
surrogate-based sensitivity as a cross-check of the Phase 5 results.
*Accept*: a dataset-size study is reported; every reported metric is computed on
untouched held-out realisations; the best model beats the baselines with stated
uncertainty; interval coverage and out-of-domain behaviour are tested; the speed claim
includes training cost and is measured, not asserted; a surrogate is declared useful only
for a named use case, or the report says it is not justified.

### Phase 7: Interactive Jupyter application

Eight notebooks (the eighth is the surrogate), widgets, Plotly figures, pressure
animation, ensemble dashboards, microseismic workflow (D-017), notebooks executed in CI,
tutorials rendered in the docs.

### Phase 8: Documentation and release

Complete API and theory docs, verification report, surrogate model card and evaluation
report, installation guide, tutorial gallery, example datasets, `v1.0.0` release.

### Phase 9 (optional, after v1.0.0): research extensions

Each extension needs its own approval and decision entry: inverse parameter estimation on
synthetic pressure data (Section 17.9), synthetic microseismic clustering experiments
(Section 17.10), neural-network or field surrogates (Section 17.8).

---

## 13. Demonstration scenario (synthetic geothermal reservoir)

2-D layer, heterogeneous log-normal matrix permeability, variable porosity, two fracture
families, one injector and one producer, no-flow boundaries, constant viscosity,
slightly compressible water.

- **A, homogeneous baseline**: no fractures; numerical behaviour baseline.
- **B, fracture corridor**: connected high-permeability corridor between wells;
  pressure communication change.
- **C, uncertain fractures**: aperture, intensity, orientation and matrix permeability
  uncertain.
- **D, ensemble forecast**: percentile envelopes, injectivity and production
  distributions, sensitivity, and the effect of microseismic constraint strength β.
- **E, surrogate** (Phase 6): a surrogate trained on scenario C/D ensemble outputs
  (for example injectivity and pressure at an observation cell) and benchmarked against
  the simulator on held-out realisations, with its applicability domain stated.

All parameters are synthetic and must be labelled so; no result represents a real field.

---

## 14. Scientific integrity

FracFlow always distinguishes (1) mathematically derived quantities, (2) numerical
approximations, (3) synthetic geological assumptions, (4) user-provided observations and
(5) model predictions. Known limitations: equivalent-continuum fractures do not resolve
discrete flow; microseismicity does not establish fracture geometry; single-phase
diffusion does not represent multiphase production; simplified wells miss near-wellbore
physics; synthetic forecasts are not validated field forecasts; ensemble uncertainty is
conditional on the chosen assumptions; a surrogate is an approximation of the
simulator, valid only inside its training domain, and inherits every simulator
limitation. Synthetic results are never presented as
measurements, and benchmark results are never fabricated.

---

## 15. Future directions

EDFM / explicit DFN, matrix-fracture transfer, full-tensor MPFA, two-phase flow,
thermal transport and heat extraction, poroelastic coupling, adaptive time stepping,
iterative solvers with AMG, 3-D grids, Sobol and distance-based GSA, ES-MDA history
matching, Bayesian calibration, field surrogates (PCA-GP, neural operators; scalar
surrogates are Phase 6), geophysical forward models linking the fracture model to observables (fracture-induced
seismic anisotropy, streaming potential, resistivity), REST API and database-backed run
management.

---

## 16. Definition of done (first release)

A user can construct a synthetic reservoir, generate a fracture network, configure wells,
run a verified transient simulation, visualise pressure interactively, generate MC/LHS
ensembles, compute percentile forecasts with the documented convention, train and
evaluate a surrogate against held-out simulator runs with a stated applicability domain,
reproduce any run from its saved configuration, read the theory and verification
documentation, and execute every notebook from a fresh environment.

The portfolio story is not "AI predicts reservoirs". It is: a verified numerical model
generates controlled fractured-reservoir experiments, uncertainty analysis characterises
the response, and a carefully evaluated surrogate accelerates repeated predictions inside
a documented applicability domain.

Correctness, reproducibility and architecture take priority over feature count.

---

## 17. Machine-learning surrogates (Phase 6)

Added in v1.2 (D-033 to D-037). Sections are numbered 17.x so earlier section numbers
stay stable.

### 17.1 Role and boundaries

ML is a distinct leaf layer (`fracflow.ml`, `ml` extra) that consumes verified ensemble
output. It is never a dependency of the solver, geology, wells, ensemble or analysis code,
and it never replaces the solver as the source of truth: **the simulator generates every
training label**. The solver must have passed its verification suite (Section 6.4) and
the ensemble must be reproducible (Phase 5) before any dataset is built.

A surrogate approximates a mapping {math}`\hat y = f_\theta(\mathbf{x})` from sampled
inputs {math}`\mathbf{x}` (geological, fracture and operating parameters, Section 7.1) to
a clearly defined simulator output {math}`y`. FracFlow runs are cheap in 2-D, so the
surrogate is justified only by repeated-query workloads (Section 17.7), never by
default.

### 17.2 Targets

Scalar targets first, each with a precise definition and units: pressure at a named
observation cell and time, maximum pressure change, injectivity index (with its explicit
{math}`p_{ref}`, D-012), time to a threshold pressure response, cumulative volume under
the Q > 0 injection convention (D-011), and an injector-producer connectivity metric.
Positive, multi-decade targets (injectivity) are modelled in log space. Full pressure
fields are a Phase 9 extension (Section 17.8).

### 17.3 Dataset

One row per realisation, built by `SurrogateDataset.from_ensemble`:

- **Features**: sampled parameters in their sampling space (log10 k, log aperture, and so
  on), fracture-network summary statistics (P21, mean length, connectivity), and
  operating controls. Features are physical, unit-tagged and documented.
- **Targets**: the quantities above, with failed realisations excluded and counted.
- **Provenance**: ensemble id and manifest hash, seed lineage, package version, solver
  settings, split assignment.

A long-format row (realisation, observation time) is allowed for time-dependent targets,
but the realisation remains the unit of splitting.

### 17.4 Splits and leakage control

- Split by realisation id before fitting any scaler, selector or model; the splitter is
  seeded from the `SeedSequence` lineage (D-014).
- Three partitions: training, validation (or cross-validation folds on the training set)
  for model selection, and a **final test set touched once** per reported result.
- `GroupKFold` over realisations for any long-format data.
- An additional parameter-space hold-out (for example the top decile of fracture
  intensity or the lowest matrix-permeability corner) tests interpolation versus
  extrapolation separately from the random test set.
- Preprocessing lives inside a pipeline fitted on training data only.

### 17.5 Models

Simple, interpretable baselines first, and every added model must beat them on held-out
data:

1. Constant (training mean) predictor, the sanity floor.
2. Ridge regression, optionally with quadratic features.
3. Random forest.
4. Histogram gradient boosting.
5. **Gaussian process** (Matérn, ARD, scaled inputs) as the primary small-data model,
   because it gives a predictive variance. A candidate for the headline surrogate at
   {math}`10^2` to {math}`10^3` runs.

Neural networks and PyTorch are not part of Phase 6. They need their own decision entry
with a demonstrated gap that the above cannot close (Section 17.8).

### 17.6 Evaluation and acceptance

Per target, on held-out realisations:

- MAE, RMSE (physical units, or log units for log targets), predictive {math}`R^2` (with
  its limits stated), maximum error and relative error where the target magnitude makes
  it meaningful.
- Residual distributions and parity plots; error binned by parameter range and by
  geological regime (for example connected versus disconnected networks), so a good mean
  error cannot hide failures in high-impact cases.
- A dataset-size (learning-curve) study, and seed-to-seed variability of the metrics.
- **Calibration**: empirical coverage of nominal 90 % intervals (Gaussian-process
  variance or conformal/quantile intervals for tree models) must be close to 90 %.
- Physical checks: monotonic responses preserved where physics demands it, predictions
  within physical bounds.
- Comparison of surrogate error with ensemble Monte Carlo error: if the surrogate error
  dominates, surrogate-based UQ is not trustworthy.
- **Applicability domain**: queries outside the training bounds or with high predictive
  uncertainty are flagged, and the flag is part of the public prediction API.

There is no universal accuracy threshold. Acceptance criteria are set per target from the
output scale and the decision it supports, written down **before** the test set is
evaluated. A surrogate is declared useful only if it beats the baselines, has stable
error across regimes, is calibrated, flags out-of-domain input, and gives a measured
speed advantage for a named use case. If it does not, the report says so; a negative
result is an acceptable deliverable.

### 17.7 Speed claim

Report the cost fairly: ensemble generation time, training and tuning time, inference
time per query (single and batched), solver time per run on the same hardware, and the
**break-even number of queries**. Targeted use cases: surrogate-based Sobol or
distance-based sensitivity needing {math}`\gtrsim 10^4` evaluations, probabilistic
forecasting with many samples, and an interactive notebook emulator. Results are
benchmarks on a stated machine, never universal speedups.

### 17.8 Later extensions (Phase 9, each needs a decision entry)

PCA/POD plus Gaussian process for pressure fields; U-Net, Fourier neural operator or
graph networks for heterogeneous fields or fracture graphs (`dl` extra, only if a
measured gap justifies it); active learning to add simulator runs where surrogate error
is high; physics-informed approaches only with a concrete advantage over the
finite-volume solver.

### 17.9 Inverse parameter estimation (optional, Phase 9)

After the surrogate is accepted, estimate uncertain parameters from **synthetic** pressure
observations, first by bounded, regularised optimisation against the simulator or
surrogate, then by Bayesian methods (ES-MDA, MCMC) if uncertainty is represented
correctly. Use twin experiments with known truth and report posterior uncertainty and
identifiability. The problem is non-unique: different fracture networks and property
combinations produce similar pressure responses, and a single point estimate is never
presented as uniquely correct.

### 17.10 Microseismic ML (optional, Phase 9)

Clustering or classification of synthetic event clouds (D-017) is a separate experiment,
evaluated against known synthetic labels. It must not imply that real fracture networks
are recovered without independent validation, and microseismic events are never treated
as fracture surfaces.

### 17.11 Reproducibility

Seeded splits and training, pinned library versions, the pipeline saved with the model,
and the artefact layout of Section 10 (D-036), including a model card: purpose, training
data provenance, inputs and outputs with units, held-out metrics, calibration, applicability
domain and known failure modes.
