"""Template package for computational geophysics applications."""

from importlib.metadata import PackageNotFoundError, version

# pyproject.toml is the single source of truth for the version.
try:
    __version__ = version("computational-geophysics-template")
except PackageNotFoundError:  # running from a source tree that is not installed
    __version__ = "0+unknown"
