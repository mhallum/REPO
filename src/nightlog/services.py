from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from hashfs import HashFS

from .schema import files_table

if TYPE_CHECKING:
    from sqlalchemy.engine import Engine

from nightlog.store import FileStore


def ingest_local_file(filename: Path, fs: FileStore, engine: Engine):

    sha256 = fs.put(filename)

    with engine.begin() as connection:
        connection.execute(
            files_table.insert().values(
                sha256=sha256,
                size_bytes=filename.stat().st_size,
                original_filename=filename.name
            )
        )
