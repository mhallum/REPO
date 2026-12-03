"""Interface for content-addressable file storage."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol


class FileStore(Protocol):
    """Protocol for content-addressable file storage."""
    def put(self, filename: Path) -> str:
        """Store a file and return its SHA-256 digest."""
