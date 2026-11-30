"""Small, read-only starter capabilities for the JARVIS runtime."""
from __future__ import annotations
import platform
import sys
from .security import Permission
from .tools import ToolRegistry, ToolSpec


def system_status() -> dict[str, str]:
    """Return non-sensitive runtime metadata; no process or account inventory."""
    return {
        "operating_system": platform.system(),
        "operating_system_release": platform.release(),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
    }


def register_safe_capabilities(registry: ToolRegistry) -> None:
    registry.register(ToolSpec(
        name="system.status",
        description="Read basic operating-system and Python runtime information.",
        permission=Permission.READ,
        handler=system_status,
    ))
