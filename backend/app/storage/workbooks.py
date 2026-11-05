"""Immutable workbook storage: files are named by their SHA-256 and never overwritten.

This module only handles bytes. It does not parse xlsx; see services/xlsx_adapter.py.
"""
from __future__ import annotations

import hashlib
import os
import re
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path

KEY_PATTERN = re.compile(r"[0-9a-f]{64}")


class StorageError(Exception):
    """Base class. Messages never contain file contents."""


class InvalidStorageKey(StorageError):
    pass


class SourceMissing(StorageError):
    pass


class SourceHashMismatch(StorageError):
    pass


class StorageUnavailable(StorageError):
    pass


@dataclass(frozen=True)
class StoredWorkbook:
    key: str
    sha256: str
    size: int


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class WorkbookStore:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)

    def path_for(self, key: str) -> Path:
        if not KEY_PATTERN.fullmatch(key):
            raise InvalidStorageKey("儲存鍵格式不正確")
        return self.root / key[:2] / key

    def ensure_ready(self) -> None:
        """Startup check: the volume must exist and be writable. Stored files are untouched."""
        try:
            self.root.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryFile(dir=self.root):
                pass
        except OSError as error:
            raise StorageUnavailable("工作簿儲存位置無法使用") from error

    def put(self, data: bytes) -> StoredWorkbook:
        sha256 = _sha256(data)
        path = self.path_for(sha256)
        stored = StoredWorkbook(key=sha256, sha256=sha256, size=len(data))
        if path.exists():
            self.read(sha256, sha256)
            return stored
        self._write_atomically(path, data)
        return stored

    def read(self, key: str, expected_sha256: str) -> bytes:
        path = self.path_for(key)
        try:
            data = path.read_bytes()
        except FileNotFoundError as error:
            raise SourceMissing("來源工作簿遺失") from error
        except OSError as error:
            raise StorageUnavailable("工作簿儲存位置無法使用") from error
        if _sha256(data) != expected_sha256:
            raise SourceHashMismatch("來源工作簿與紀錄不符")
        return data

    def verify_all(self, expected: dict[str, str]) -> list[str]:
        """Return the keys that are missing or damaged. Used after a restore."""
        bad = []
        for key, sha256 in expected.items():
            try:
                self.read(key, sha256)
            except StorageError:
                bad.append(key)
        return bad

    def _write_atomically(self, path: Path, data: bytes) -> None:
        temp_name = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            handle, temp_name = tempfile.mkstemp(dir=path.parent, prefix=".partial-")
            with os.fdopen(handle, "wb") as temp:
                temp.write(data)
                temp.flush()
                os.fsync(temp.fileno())
            os.replace(temp_name, path)
            temp_name = None
            path.chmod(stat.S_IREAD)
        except OSError as error:
            raise StorageUnavailable("工作簿無法寫入") from error
        finally:
            if temp_name is not None:
                try:
                    os.unlink(temp_name)
                except OSError:
                    pass
