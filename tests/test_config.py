import os

import pytest

from geoapp.config import PATHS, PROJECT_ROOT, database_url


def test_project_layout():
    assert (PROJECT_ROOT / "pyproject.toml").is_file()
    assert PATHS.data_raw == PROJECT_ROOT / "data" / "raw"
    assert PATHS.figures.parent == PATHS.results


def test_database_url_env_override(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@h:1/d")
    assert database_url() == "postgresql+psycopg://u:p@h:1/d"


@pytest.mark.integration
def test_postgis_available():
    sqlalchemy = pytest.importorskip("sqlalchemy")
    db = pytest.importorskip("geoapp.db")

    if "DATABASE_URL" not in os.environ:
        pytest.skip("DATABASE_URL not set")
    try:
        with db.get_engine().connect() as conn:
            version = conn.execute(sqlalchemy.text("SELECT PostGIS_Version()")).scalar()
    except sqlalchemy.exc.OperationalError:
        pytest.skip("database not reachable")
    assert version
