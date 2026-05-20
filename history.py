from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, List

from models import Record


class HistoryRepository:
    HEADER = [
        "date",
        "time",
        "meal",
        "glucose",
        "carbs",
        "insulin",
        "insulin_override",
    ]

    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self._migrate_if_needed()

    def _ensure_file(self) -> None:
        if self.path.exists() and self.path.stat().st_size > 0:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=self.HEADER)
            writer.writeheader()

    def _migrate_if_needed(self) -> None:
        if not self.path.exists() or self.path.stat().st_size == 0:
            return

        with self.path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            fieldnames = reader.fieldnames or []
            if "timing" not in fieldnames:
                return
            records = [Record.from_row(row) for row in reader]

        self._write_records(records)

    def _write_records(self, records: Iterable[Record]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=self.HEADER)
            writer.writeheader()
            for record in records:
                writer.writerow(record.to_row())

    def load(self) -> List[Record]:
        if not self.path.exists() or self.path.stat().st_size == 0:
            return []
        with self.path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            return [Record.from_row(row) for row in reader]

    def save_all(self, records: Iterable[Record]) -> None:
        self._ensure_file()
        self._write_records(records)

    def append(self, record: Record) -> None:
        self._ensure_file()
        with self.path.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=self.HEADER)
            writer.writerow(record.to_row())

    def export(self, records: Iterable[Record], output_path: str) -> None:
        export_path = Path(output_path)
        export_path.parent.mkdir(parents=True, exist_ok=True)
        with export_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=self.HEADER)
            writer.writeheader()
            for record in records:
                writer.writerow(record.to_row())
