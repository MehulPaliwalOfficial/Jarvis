"""Persistent, local conversation sessions stored in SQLite."""
from __future__ import annotations

import re
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from .providers.base import ChatMessage

_SESSION_ID = re.compile(r"^[a-zA-Z0-9_-]{1,80}$")


class ConversationStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """CREATE TABLE IF NOT EXISTS conversation_messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                        content TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )"""
                )
                connection.execute(
                    "CREATE INDEX IF NOT EXISTS idx_conversation_session ON conversation_messages(session_id, id)"
                )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _validate_session(session_id: str) -> str:
        if not isinstance(session_id, str) or not _SESSION_ID.fullmatch(session_id):
            raise ValueError("Session IDs may contain only letters, numbers, '_' and '-'.")
        return session_id

    def append(self, session_id: str, role: str, content: str) -> int:
        session = self._validate_session(session_id)
        if role not in {"user", "assistant"}:
            raise ValueError("Conversation role must be user or assistant.")
        if not isinstance(content, str):
            raise ValueError("Message content must be text.")
        value = content.strip()
        if not value or len(value) > 20_000:
            raise ValueError("Message must contain 1-20,000 characters.")
        timestamp = datetime.now(timezone.utc).isoformat()
        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    "INSERT INTO conversation_messages(session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                    (session, role, value, timestamp),
                )
                return int(cursor.lastrowid)

    def history(self, session_id: str, limit: int = 20) -> list[ChatMessage]:
        session = self._validate_session(session_id)
        safe_limit = max(2, min(int(limit), 100))
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT role, content FROM conversation_messages WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                (session, safe_limit),
            ).fetchall()
        return [ChatMessage(row["role"], row["content"]) for row in reversed(rows)]

    def clear(self, session_id: str) -> int:
        session = self._validate_session(session_id)
        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    "DELETE FROM conversation_messages WHERE session_id = ?", (session,)
                )
                return cursor.rowcount
