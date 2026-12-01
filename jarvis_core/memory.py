"""Small local SQLite memory store.

Writes are explicit: callers must invoke remember(). No background collection or
automatic capture is performed by this module.
"""
from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path


class MemoryStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """CREATE TABLE IF NOT EXISTS memories (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        content TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )"""
                )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def remember(self, content: str) -> int:
        if not isinstance(content, str):
            raise ValueError("Memory content must be text.")
        value = content.strip()
        if not value:
            raise ValueError("Memory content cannot be empty.")
        if len(value) > 10_000:
            raise ValueError("Memory content is too long (maximum 10,000 characters).")
        timestamp = datetime.now(timezone.utc).isoformat()
        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    "INSERT INTO memories(content, created_at) VALUES (?, ?)",
                    (value, timestamp),
                )
                return int(cursor.lastrowid)

    def search(self, query: str, limit: int = 20) -> list[dict[str, object]]:
        if not isinstance(query, str):
            return []
        term = query.strip()
        if not term:
            return []
        safe_limit = max(1, min(int(limit), 100))
        escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """SELECT id, content, created_at FROM memories
                   WHERE content LIKE ? ESCAPE '\\'
                   ORDER BY id DESC LIMIT ?""",
                (f"%{escaped}%", safe_limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def list_recent(self, limit: int = 20) -> list[dict[str, object]]:
        safe_limit = max(1, min(int(limit), 100))
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT id, content, created_at FROM memories ORDER BY id DESC LIMIT ?",
                (safe_limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def forget(self, memory_id: int) -> bool:
        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute("DELETE FROM memories WHERE id = ?", (int(memory_id),))
                return cursor.rowcount > 0
