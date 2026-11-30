"""Fixtures for cli testing"""

import pytest
from click.testing import CliRunner
from sqlalchemy import create_engine

from nightlog.schema import metadata

# pylint: disable=redefined-outer-name


@pytest.fixture(autouse=True)
def isolate_environment(monkeypatch):
    """Prevent environment variables from leaking into tests."""
    monkeypatch.delenv("NIGHTLOG_ROOT", raising=False)
    monkeypatch.delenv("NIGHTLOG_DATABASE_URL", raising=False)


@pytest.fixture
def test_root(tmp_path):
    """Provide a temporary archive root."""
    return tmp_path / "nightlog"


@pytest.fixture
def engine(tmp_path):
    """Provide an initialized SQLite test database engine."""
    database_url = f"sqlite:///{tmp_path / 'nightlog.db'}"
    engine = create_engine(database_url)

    metadata.create_all(engine)

    yield engine

    engine.dispose()

@pytest.fixture
def runner(test_root, engine):
    """Provide a configured CLI test runner."""
    return CliRunner(
        env={
            "NIGHTLOG_ROOT": str(test_root),
            "NIGHTLOG_DATABASE_URL": str(engine.url),
        }
    )
