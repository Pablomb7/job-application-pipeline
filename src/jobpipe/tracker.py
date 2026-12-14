"""Stage 6: keep a record of every application in a local SQLite database."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

STATUSES = ("proposed", "approved", "sent", "interview", "rejected", "offer", "discarded")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    offer_id   TEXT PRIMARY KEY,
    company    TEXT NOT NULL,
    title      TEXT NOT NULL,
    score      REAL NOT NULL,
    status     TEXT NOT NULL,
    updated_at TEXT NOT NULL
)
"""


class Tracker:
    def __init__(self, path: str | Path = "applications.db") -> None:
        self.path = str(path)
        with closing(self._connect()) as con, con:
            con.execute(_SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def propose(self, offer_id: str, company: str, title: str, score: float) -> None:
        """Add an offer as 'proposed'. Existing applications keep their status."""
        with closing(self._connect()) as con, con:
            con.execute(
                "INSERT OR IGNORE INTO applications VALUES (?, ?, ?, ?, 'proposed', ?)",
                (offer_id, company, title, score, self._now()),
            )

    def set_status(self, offer_id: str, status: str) -> None:
        if status not in STATUSES:
            raise ValueError(f"Unknown status '{status}'. Use one of: {', '.join(STATUSES)}")
        with closing(self._connect()) as con, con:
            cur = con.execute(
                "UPDATE applications SET status = ?, updated_at = ? WHERE offer_id = ?",
                (status, self._now(), offer_id),
            )
            if cur.rowcount == 0:
                raise KeyError(f"No application with offer id '{offer_id}'")

    def summary(self) -> dict[str, int]:
        with closing(self._connect()) as con:
            rows = con.execute("SELECT status, COUNT(*) FROM applications GROUP BY status")
            return dict(rows.fetchall())

    def list(self) -> list[tuple]:
        with closing(self._connect()) as con:
            return con.execute(
                "SELECT offer_id, company, title, score, status "
                "FROM applications ORDER BY score DESC"
            ).fetchall()
