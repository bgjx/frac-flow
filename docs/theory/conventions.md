# Conventions

These conventions are binding for every module, test and notebook. Each is a recorded
decision in the {doc}`decision log <../design/decisions>`.

## Units (D-024)

The core works in SI units only. Field units are converted once, at the input boundary,
with the constants in {mod}`fracflow.units`.

| Quantity | Unit |
| --- | --- |
| length, thickness | m |
| time | s |
| pressure | Pa |
| permeability | m² |
| dynamic viscosity | Pa·s |
| compressibility | Pa⁻¹ |
| volumetric rate | m³/s |
| porosity, saturation | dimensionless |

```python
from fracflow.units import BAR, CENTIPOISE, MILLIDARCY

permeability = 50 * MILLIDARCY  # m²
pressure = 250 * BAR  # Pa
viscosity = 0.5 * CENTIPOISE  # Pa·s
```

## Arrays and the grid (D-003)

Every cell field has shape `(ny, nx)`, C order, `float64`. Axis 0 is y (south to north),
axis 1 is x (west to east). The linear cell index is `k = j * nx + i`, and cell centres
are `x_i = x0 + (i + 0.5) Δx`, `y_j = y0 + (j + 0.5) Δy`. xarray dimensions are named
`("y", "x")`, and images are drawn with `origin="lower"`.

## Wells (D-011)

Volumetric rate $Q > 0$ is **injection** and $Q < 0$ is **production**, in the core and in
every stored result. Positive production quantities exist only in the analysis layer,
under explicitly different names.

## Fracture orientation (D-013)

Fracture strike is an azimuth in degrees, clockwise from north (+y), as axial data in
$[0, 180)$. The unit tangent is $\mathbf{t} = (\sin\theta, \cos\theta)$ in $(x, y)$.

## Percentiles (D-019)

Percentiles are **non-exceedance**: P90 is the 90th percentile of the outcome
distribution, so 90 % of realisations are less than or equal to it. This is the opposite
of the SPE-PRMS exceedance convention, where P90 is the low case. Every API and plot
that reports percentiles states the convention.

## Randomness (D-014)

No global random state. Stochastic functions take a {class}`numpy.random.Generator`, and
ensembles derive independent generators from one root {class}`numpy.random.SeedSequence`
(see {mod}`fracflow.random`). The root entropy and each spawn key are stored in the
provenance of every result.

## Errors (D-026)

Failures raise exceptions from {mod}`fracflow.errors`. Functions never return NaN or
otherwise invalid fields silently.

## Layering (D-025)

A sub-package may import only from its own layer or a lower one:

```text
units, errors, random, config
        ↓
      grid
        ↓
geology, fluids, wells
        ↓
    simulation
        ↓
analysis, ensemble
        ↓
io, visualization, db     (leaf layers; the core never imports them)
```

The rule is enforced by `tests/unit/test_architecture.py`.
