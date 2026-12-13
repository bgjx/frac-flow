"""Readers and writers for FracFlow data (Phase 1-5).

Planned modules: ``catalog`` (microseismic CSV), ``configuration`` (JSON), ``results``
(xarray / NetCDF) and ``provenance`` (version, git commit, configuration hash and seed
lineage, D-021). Library functions take explicit paths and never rely on the current
directory.
"""
