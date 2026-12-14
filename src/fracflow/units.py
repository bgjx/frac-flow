"""SI constants and field-unit conversion factors.

The FracFlow core works exclusively in SI units (decision D-024): metres, seconds,
pascals, square metres for permeability and pascal-seconds for viscosity. Field units
are converted at the input boundary by multiplying with the constants defined here, so
user code states its units explicitly:

>>> from fracflow.units import BAR, CENTIPOISE, MILLIDARCY
>>> permeability = 100 * MILLIDARCY  # m^2
>>> pressure = 250 * BAR  # Pa
>>> viscosity = 0.5 * CENTIPOISE  # Pa.s

To convert an SI value back for display, divide by the same constant:

>>> round(pressure / BAR)
250
"""

from __future__ import annotations

__all__ = [
    "BAR",
    "CENTIPOISE",
    "DARCY",
    "DAY",
    "HOUR",
    "KILOPASCAL",
    "MEGAPASCAL",
    "MILLIDARCY",
    "PSI",
    "YEAR",
]

#: One hour in seconds.
HOUR: float = 3600.0
#: One day in seconds.
DAY: float = 86400.0
#: One Julian year (365.25 days) in seconds.
YEAR: float = 365.25 * DAY

#: One kilopascal in pascals.
KILOPASCAL: float = 1.0e3
#: One megapascal in pascals.
MEGAPASCAL: float = 1.0e6
#: One bar in pascals.
BAR: float = 1.0e5
#: One pound-force per square inch in pascals.
PSI: float = 6894.757293168361

#: One centipoise in Pa.s.
CENTIPOISE: float = 1.0e-3

#: One darcy in m^2, defined as 1 cP * (1 cm^3/s) / (1 cm^2 * 1 atm/cm).
DARCY: float = 1.0e-3 * 1.0e-6 / (1.0e-4 * 101325.0 / 1.0e-2)
#: One millidarcy in m^2.
MILLIDARCY: float = DARCY / 1000.0
