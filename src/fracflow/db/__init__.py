"""PostGIS access. Requires the ``db`` extra (``uv sync --extra db``)."""

from __future__ import annotations

from sqlalchemy import Engine, create_engine

from fracflow.config import database_url


def get_engine(url: str | None = None) -> Engine:
    """Create a SQLAlchemy engine for the project database."""
    return create_engine(url or database_url(), pool_pre_ping=True)
