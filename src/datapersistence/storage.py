"""Generic JSON-file-backed storage with atomic writes.

This module provides a small, reusable building block used by the
repository classes: it reads/writes a list of dict records to a JSON
file on disk, and guarantees that a crash or concurrent access within
the same process cannot corrupt the file on disk (atomic replace +
an in-process lock).
"""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any


class JsonFileStore:
    """Loads/saves a list of JSON-serializable dict records to a file.

    Writes are atomic: content is first written to a temporary file in
    the same directory, then moved into place with ``os.replace``,
    which is atomic on both POSIX and Windows. This means a process
    crash mid-write can never leave a half-written / corrupted data
    file behind.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self._lock = threading.Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write_raw([])

    def load(self) -> list[dict[str, Any]]:
        with self._lock:
            if not self.path.exists():
                return []
            text = self.path.read_text(encoding="utf-8").strip()
            if not text:
                return []
            try:
                data = json.loads(text)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Data file {self.path} is corrupted: {exc}"
                ) from exc
            if not isinstance(data, list):
                raise ValueError(f"Data file {self.path} must contain a JSON list")
            return data

    def save(self, records: list[dict[str, Any]]) -> None:
        with self._lock:
            self._write_raw(records)

    def _write_raw(self, records: list[dict[str, Any]]) -> None:
        tmp_path = self.path.with_suffix(self.path.suffix + ".tmp")
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, self.path)
