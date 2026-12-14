"""FracFlow: microseismic-constrained, ensemble-based modelling of fractured reservoirs.

The package is organised in layers; a sub-package may only import from its own layer or
a lower one (decision D-025)::

    units, errors, random
            |
          grid
            |
    geology, fluids, wells
            |
        simulation
            |
    analysis, ensemble
            |
    io, visualization, db

Conventions shared by every sub-package are documented in the *Conventions* page of the
documentation: SI units (D-024), ``(ny, nx)`` arrays (D-003), injection-positive wells
(D-011), azimuth clockwise from north (D-013) and non-exceedance percentiles (D-019).
"""

from importlib.metadata import PackageNotFoundError, version

__all__ = ["__version__"]

# pyproject.toml is the single source of truth for the version.
try:
    __version__ = version("frac-flow")
except PackageNotFoundError:  # running from a source tree that is not installed
    __version__ = "0+unknown"
