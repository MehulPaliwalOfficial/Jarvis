"""Typed capability registry with strict argument validation and policy checks."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any, Callable

from .security import Permission, SecurityPolicy

ToolHandler = Callable[..., Any]
_TOOL_NAME = re.compile(r"^[a-z][a-z0-9_.-]{1,63}$")
_EXECUTION_AUTHORITY = object()


@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    description: str
    permission: Permission
    handler: ToolHandler
    argument_schema: dict[str, str] = field(default_factory=dict)
    required_arguments: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ToolResult:
    ok: bool
    value: Any = None
    error: str | None = None
    requires_confirmation: bool = False


class ToolRegistry:
    _SUPPORTED_TYPES = {"string", "integer", "number", "boolean", "object", "array"}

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
        if not isinstance(spec.argument_schema, dict) or any(
            not isinstance(key, str) or kind not in self._SUPPORTED_TYPES
            for key, kind in spec.argument_schema.items()
        ):
            raise ValueError("Tool argument schema contains an unsupported field or type.")
        if len(set(spec.required_arguments)) != len(spec.required_arguments):
            raise ValueError("Required arguments must be unique.")
        if any(key not in spec.argument_schema for key in spec.required_arguments):
            raise ValueError("Required arguments must exist in the argument schema.")
        self._tools[spec.name] = spec

    def get(self, name: str) -> ToolSpec | None:
        return self._tools.get(name)

    def validate_arguments(self, name: str, arguments: dict[str, Any]) -> str | None:
        tool = self._tools.get(name)
        if tool is None:
            return f"Unknown tool: {name}"
        if not isinstance(arguments, dict):
            return "Tool arguments must be an object."
        unexpected = set(arguments) - set(tool.argument_schema)
        if unexpected:
            return "Unexpected argument(s): " + ", ".join(sorted(unexpected))
        missing = set(tool.required_arguments) - set(arguments)
        if missing:
            return "Missing required argument(s): " + ", ".join(sorted(missing))
        for key, value in arguments.items():
            expected = tool.argument_schema[key]
            valid = {
                "string": lambda v: isinstance(v, str) and len(v) <= 4096,
                "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
                "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v),
                "boolean": lambda v: isinstance(v, bool),
                "object": lambda v: isinstance(v, dict) and len(v) <= 50,
                "array": lambda v: isinstance(v, list) and len(v) <= 100,
            }[expected]
            if not valid(value):
                return f"Argument '{key}' must be {expected}."
        return None

    def describe(self) -> list[dict[str, Any]]:
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "permission": tool.permission.value,
                "arguments": tool.argument_schema,
                "required_arguments": list(tool.required_arguments),
            }
            for tool in sorted(self._tools.values(), key=lambda item: item.name)
        ]

    def invoke(self, name: str, *, confirmed: bool = False, **kwargs: Any) -> ToolResult:
        """Public invocation is read-only; side effects must pass the approval gateway."""
        return self._invoke(name, confirmed=confirmed, authority=None, **kwargs)

    def _invoke(self, name: str, *, confirmed: bool, authority: object | None, **kwargs: Any) -> ToolResult:
        tool = self._tools.get(name)
        if tool is None:
            return ToolResult(False, error=f"Unknown tool: {name}")
        validation_error = self.validate_arguments(name, kwargs)
        if validation_error:
            return ToolResult(False, error=validation_error)
        if tool.permission is not Permission.READ and authority is not _EXECUTION_AUTHORITY:
            return ToolResult(False, error="Side-effecting tools must use the approval gateway.", requires_confirmation=True)
        decision = self._policy.evaluate(tool.permission, confirmed=confirmed)
        if not decision.allowed:
            return ToolResult(False, error=decision.reason, requires_confirmation=decision.requires_confirmation)
        try:
            return ToolResult(True, value=tool.handler(**kwargs))
        except Exception as exc:
            return ToolResult(False, error=f"{type(exc).__name__}: operation failed")
