"""Database schema definitions."""

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    DateTime,
    MetaData,
    String,
    Table,
    Text,
)
from sqlalchemy.sql.functions import now

metadata = MetaData()

files_table = Table(
    "files",
    metadata,
    Column("sha256", String(64), primary_key=True),
    Column("size_bytes", BigInteger, nullable=False),
    Column("original_filename", Text, nullable=False, index=True),
    Column(
        "stored_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=now(),
    ),

    CheckConstraint(
        "size_bytes >= 0",
        name="ck_files_size_bytes",
    ),
)
