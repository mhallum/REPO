"""Centralized database engine creation and configuration."""

from sqlalchemy import Engine, create_engine


def make_engine(database_url: str) -> Engine:
    """Create a SQLAlchemy engine for the specified database URL."""
    return create_engine(database_url)
