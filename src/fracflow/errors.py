"""Exception hierarchy for FracFlow (decision D-026).

Failures raise one of these exceptions instead of returning NaN or invalid fields. All
of them derive from :class:`FracFlowError`, so callers can catch library errors without
catching unrelated ones, and the validation errors also derive from the matching builtin
(``ValueError``, ``RuntimeError``) so generic handlers keep working.

>>> from fracflow.errors import ConfigurationError, FracFlowError
>>> try:
...     raise ConfigurationError("porosity must be in (0, 1), got 1.2")
... except FracFlowError as error:
...     print(error)
porosity must be in (0, 1), got 1.2
"""

from __future__ import annotations

__all__ = [
    "ConfigurationError",
    "DataError",
    "FracFlowError",
    "MassBalanceError",
    "SolverError",
]


class FracFlowError(Exception):
    """Base class of every exception raised deliberately by FracFlow."""


class ConfigurationError(FracFlowError, ValueError):
    """A configuration, parameter or input array is invalid.

    Raised for physically invalid values (negative viscosity), inconsistent shapes and
    unsupported option combinations, before any computation starts.
    """


class DataError(FracFlowError, ValueError):
    """External data (a catalog or a stored result) violates its schema or its units."""


class SolverError(FracFlowError, RuntimeError):
    """The numerical solution failed or cannot be trusted.

    Raised for failed factorisations, non-finite pressures and unmet solver tolerances.
    """


class MassBalanceError(SolverError):
    """The discrete mass balance exceeded its round-off-scaled tolerance (D-008)."""
