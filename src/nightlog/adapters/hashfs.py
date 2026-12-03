from pathlib import Path

from hashfs import HashFS

class HashFSFileStore:
    def __init__(self, root: Path) -> None:
        self._fs = HashFS(root=root/"cas")

    def put(self, filename: Path) -> str:
        address = self._fs.put(
            filename,
            extension=filename.suffix.lstrip("."),
        )
        return address.id