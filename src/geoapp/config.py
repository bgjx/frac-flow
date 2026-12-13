"""Project paths and environment-driven settings."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

# src/<package>/config.py -> project root is three levels up
PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Paths:
    """Standard project directories (see README for their purpose)."""

    root: Path = PROJECT_ROOT
    configs: Path = field(init=False)
    data_raw: Path = field(init=False)
    data_interim: Path = field(init=False)
    data_processed: Path = field(init=False)
    data_external: Path = field(init=False)
    models: Path = field(init=False)
    results: Path = field(init=False)
    figures: Path = field(init=False)
    tables: Path = field(init=False)

    def __post_init__(self) -> None:
        """Derive every directory from ``root``."""
        set_ = object.__setattr__  # frozen dataclass
        set_(self, "configs", self.root / "configs")
        set_(self, "data_raw", self.root / "data" / "raw")
        set_(self, "data_interim", self.root / "data" / "interim")
        set_(self, "data_processed", self.root / "data" / "processed")
        set_(self, "data_external", self.root / "data" / "external")
        set_(self, "models", self.root / "models")
        set_(self, "results", self.root / "results")
        set_(self, "figures", self.root / "results" / "figures")
        set_(self, "tables", self.root / "results" / "tables")


PATHS = Paths()


def database_url() -> str:
    """SQLAlchemy URL of the PostGIS database (``DATABASE_URL`` env var)."""
    return os.environ.get(
        "DATABASE_URL", "postgresql+psycopg://geo:geo@localhost:5433/geodb"
    )
