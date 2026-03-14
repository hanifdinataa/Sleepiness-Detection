from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(slots=True)
class LogRecord:
    event_type: str
    status: str
    ear: float
    mar: float
    detail: str


class EventLogger:
    def __init__(self, log_dir: str) -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        filename = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        self.log_path = self.log_dir / filename
        self._file = self.log_path.open("w", newline="", encoding="utf-8")
        self._writer = csv.writer(self._file)
        self._writer.writerow(["timestamp", "event_type", "status", "ear", "mar", "detail"])
        self._file.flush()

    def log(self, record: LogRecord) -> None:
        self._writer.writerow(
            [
                datetime.now().isoformat(timespec="seconds"),
                record.event_type,
                record.status,
                f"{record.ear:.4f}",
                f"{record.mar:.4f}",
                record.detail,
            ]
        )
        self._file.flush()

    def close(self) -> None:
        self._file.close()
