"""Typed capability registry with policy checks at the execution boundary."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable

from .security import Permission, SecurityPolicy

ToolHandler = Callable[..., Any]
_TOOL_NAME = re.compile(r"^[a-z][a-z0-9_.-]{1,63}$")


@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    description: str
    permission: Permission
    handler: ToolHandler


@dataclass(frozen=True, slots=True)
class ToolResult:
    ok: bool
    value: Any = None
    error: str | None = None
    requires_confirmation: bool = False


class ToolRegistry:
    def __init__(self, policy: SecurityPolicy | None = None) -> None:
        self._tools: dict[str, ToolSpec] = {}
        self._policy = policy or SecurityPolicy()

    def register(self, spec: ToolSpec) -> None:
        if not _TOOL_NAME.fullmatch(spec.name):
            raise ValueError("Tool names must be lowercase identifiers (2-64 chars).")
        if spec.name in self._tools:
            raise ValueError(f"Tool already registered: {spec.name}")
        if not callable(spec.handler):
            raise TypeError("Tool handler must be callable.")
        self._tools[spec.name] = spec

    def describe(self) -> list[dict[str, str]]:
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "permission": tool.permission.value,
            }
            for tool in sorted(self._tools.values(), key=lambda item: item.name)
        ]

    def invoke(self, name: str, *, confirmed: bool = False, **kwargs: Any) -> ToolResult:
        tool = self._tools.get(name)
        if tool is None:
            return ToolResult(False, error=f"Unknown tool: {name}")

        decision = self._policy.evaluate(tool.permission, confirmed=confirmed)
        if not decision.allowed:
            return ToolResult(
                False,
                error=decision.reason,
                requires_confirmation=decision.requires_confirmation,
            )

        try:
            return ToolResult(True, value=tool.handler(**kwargs))
        except Exception as exc:
            return ToolResult(False, error=f"{type(exc).__name__}: {exc}")
