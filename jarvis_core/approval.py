"""One-time, action-bound approvals and an append-only local audit trail."""
from __future__ import annotations

import hashlib
import json
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .security import Permission
from .tools import ToolRegistry, ToolResult, _EXECUTION_AUTHORITY


def _canonical_action(tool_name: str, arguments: dict[str, Any]) -> str:
    return json.dumps({"tool": tool_name, "arguments": arguments}, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class ApprovalStore:
    """Stores hashed, expiring approvals bound to one exact tool invocation."""

    def __init__(self, database_path: Path, *, ttl_seconds: int = 120) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.ttl_seconds = max(30, min(int(ttl_seconds), 600))
        with closing(self._connect()) as db:
            with db:
                db.execute("""CREATE TABLE IF NOT EXISTS approvals (
                    token_hash TEXT PRIMARY KEY, action_hash TEXT NOT NULL,
                    expires_at TEXT NOT NULL, consumed_at TEXT
                )""")
                db.execute("""CREATE TABLE IF NOT EXISTS tool_audit (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, tool_name TEXT NOT NULL,
                    action_hash TEXT NOT NULL, outcome TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )""")

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database_path, timeout=10)

    def approve(self, tool_name: str, arguments: dict[str, Any]) -> str:
        """Issue only after a trusted interface has received explicit user approval."""
        action = _canonical_action(tool_name, arguments)
        action_hash = hashlib.sha256(action.encode("utf-8")).hexdigest()
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        expires = (datetime.now(timezone.utc) + timedelta(seconds=self.ttl_seconds)).isoformat()
        with closing(self._connect()) as db:
            with db:
                db.execute(
                    "INSERT INTO approvals(token_hash, action_hash, expires_at) VALUES (?, ?, ?)",
                    (token_hash, action_hash, expires),
                )
        return token

    def consume(self, token: str, tool_name: str, arguments: dict[str, Any]) -> bool:
        if not isinstance(token, str) or not token:
            return False
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        action_hash = hashlib.sha256(_canonical_action(tool_name, arguments).encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc).isoformat()
        with closing(self._connect()) as db:
            with db:
                cursor = db.execute(
                    """UPDATE approvals SET consumed_at = ?
                       WHERE token_hash = ? AND action_hash = ? AND consumed_at IS NULL AND expires_at >= ?""",
                    (now, token_hash, action_hash, now),
                )
                return cursor.rowcount == 1

    def audit(self, tool_name: str, arguments: dict[str, Any], outcome: str) -> None:
        action_hash = hashlib.sha256(_canonical_action(tool_name, arguments).encode("utf-8")).hexdigest()
        with closing(self._connect()) as db:
            with db:
                db.execute(
                    "INSERT INTO tool_audit(tool_name, action_hash, outcome, created_at) VALUES (?, ?, ?, ?)",
                    (tool_name, action_hash, outcome[:120], datetime.now(timezone.utc).isoformat()),
                )

    def recent_audit(self, limit: int = 50) -> list[dict[str, str]]:
        safe_limit = max(1, min(int(limit), 200))
        with closing(self._connect()) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute(
                "SELECT tool_name, action_hash, outcome, created_at FROM tool_audit ORDER BY id DESC LIMIT ?",
                (safe_limit,),
            ).fetchall()
        return [dict(row) for row in rows]


class ToolExecutionService:
    """The execution gateway. Side effects require a one-time approval token."""

    def __init__(self, registry: ToolRegistry, approvals: ApprovalStore) -> None:
        self.registry = registry
        self.approvals = approvals

    def execute(self, tool_name: str, arguments: dict[str, Any], *, approval_token: str | None = None) -> ToolResult:
        tool = self.registry.get(tool_name)
        if tool is None:
            self.approvals.audit(tool_name, arguments if isinstance(arguments, dict) else {}, "rejected: unknown tool")
            return ToolResult(False, error=f"Unknown tool: {tool_name}")
        validation_error = self.registry.validate_arguments(tool_name, arguments)
        if validation_error:
            self.approvals.audit(tool_name, arguments if isinstance(arguments, dict) else {}, "rejected: invalid arguments")
            return ToolResult(False, error=validation_error)
        if tool.permission is Permission.EXECUTE:
            self.approvals.audit(tool_name, arguments, "rejected: execution disabled")
            return ToolResult(False, error="Arbitrary code and shell execution are disabled.")
        confirmed = False
        if tool.permission is not Permission.READ:
            confirmed = self.approvals.consume(approval_token or "", tool_name, arguments)
            if not confirmed:
                self.approvals.audit(tool_name, arguments, "rejected: approval missing, expired, or mismatched")
                return ToolResult(False, error="A valid, unexpired approval for this exact action is required.", requires_confirmation=True)
        result = self.registry._invoke(
            tool_name, confirmed=confirmed, authority=_EXECUTION_AUTHORITY, **arguments
        )
        self.approvals.audit(tool_name, arguments, "success" if result.ok else "failed")
        return result
