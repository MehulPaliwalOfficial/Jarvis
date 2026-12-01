"""Explicitly managed local reminders backed by SQLite.

This store does not run a background scheduler or send notifications. It only
persists reminders and reports which ones are due when the app asks.
"""
from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path


class ReminderError(ValueError):
    pass


class ReminderStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            with db:
                db.execute(
                    """CREATE TABLE IF NOT EXISTS reminders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        due_at TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        completed_at TEXT
                    )"""
                )
                db.execute(
                    "CREATE INDEX IF NOT EXISTS idx_reminders_due ON reminders(completed_at, due_at)"
                )

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database_path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    @staticmethod
    def _parse_due(value: str) -> datetime:
        if not isinstance(value, str) or len(value) > 64:
            raise ReminderError("Due time must be an ISO-8601 timestamp with a timezone.")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ReminderError("Due time must be a valid ISO-8601 timestamp.") from None
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ReminderError("Due time must include a timezone offset, such as +05:30 or Z.")
        return parsed.astimezone(timezone.utc)

    def add(self, title: str, due_at: str) -> dict[str, object]:
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 240:
            raise ReminderError("Reminder title must contain 1-240 characters.")
        due = self._parse_due(due_at)
        now = datetime.now(timezone.utc)
        with closing(self._connect()) as db:
            with db:
                cursor = db.execute(
                    "INSERT INTO reminders(title, due_at, created_at) VALUES (?, ?, ?)",
                    (title.strip(), due.isoformat(), now.isoformat()),
                )
                reminder_id = int(cursor.lastrowid)
        return {"id": reminder_id, "title": title.strip(), "due_at": due.isoformat(), "completed": False}

    def list(self, include_completed: bool = False, limit: int = 50) -> list[dict[str, object]]:
        safe_limit = max(1, min(int(limit), 100))
        query = "SELECT id, title, due_at, created_at, completed_at FROM reminders"
        params: tuple[object, ...] = ()
        if not include_completed:
            query += " WHERE completed_at IS NULL"
        query += " ORDER BY due_at ASC, id ASC LIMIT ?"
        params += (safe_limit,)
        with closing(self._connect()) as db:
            rows = db.execute(query, params).fetchall()
        return [
            {"id": row["id"], "title": row["title"], "due_at": row["due_at"],
             "created_at": row["created_at"], "completed": row["completed_at"] is not None}
            for row in rows
        ]

    def due(self, now: datetime | None = None, limit: int = 50) -> list[dict[str, object]]:
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None or current.utcoffset() is None:
            raise ReminderError("Current time must be timezone-aware.")
        safe_limit = max(1, min(int(limit), 100))
        with closing(self._connect()) as db:
            rows = db.execute(
                """SELECT id, title, due_at FROM reminders
                   WHERE completed_at IS NULL AND due_at <= ?
                   ORDER BY due_at ASC, id ASC LIMIT ?""",
                (current.astimezone(timezone.utc).isoformat(), safe_limit),
            ).fetchall()
        return [{"id": row["id"], "title": row["title"], "due_at": row["due_at"]} for row in rows]

    def complete(self, reminder_id: int) -> bool:
        if isinstance(reminder_id, bool) or not isinstance(reminder_id, int) or reminder_id < 1:
            raise ReminderError("Reminder ID must be a positive integer.")
        with closing(self._connect()) as db:
            with db:
                cursor = db.execute(
                    "UPDATE reminders SET completed_at = ? WHERE id = ? AND completed_at IS NULL",
                    (datetime.now(timezone.utc).isoformat(), reminder_id),
                )
                return cursor.rowcount == 1
