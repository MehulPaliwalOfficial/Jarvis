"""Safe starter capabilities and a confined local workspace adapter."""
from __future__ import annotations

import platform
import sys
from pathlib import Path

from .app_control import AppController
from .security import Permission
from .tools import ToolRegistry, ToolSpec
from .workspace import Workspace


def system_status() -> dict[str, str]:
    """Return non-sensitive runtime metadata; no process or account inventory."""
    return {
        "operating_system": platform.system(),
        "operating_system_release": platform.release(),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
    }


def register_safe_capabilities(registry: ToolRegistry, workspace_root: Path | None = None) -> None:
    workspace = Workspace(workspace_root or (Path.home() / ".jarvis" / "workspace"))
    apps = AppController()
    registry.register(ToolSpec(
        name="system.status",
        description="Read basic operating-system and Python runtime information.",
        permission=Permission.READ,
        handler=system_status,
    ))
    registry.register(ToolSpec(
        name="workspace.list",
        description="List entries in the dedicated JARVIS workspace directory.",
        permission=Permission.READ,
        handler=workspace.list_files,
        argument_schema={"path": "string"},
    ))
    registry.register(ToolSpec(
        name="workspace.read",
        description="Read a bounded UTF-8 text file inside the dedicated JARVIS workspace.",
        permission=Permission.READ,
        handler=workspace.read_file,
        argument_schema={"path": "string"},
        required_arguments=("path",),
    ))
    registry.register(ToolSpec(
        name="workspace.search",
        description="Search text in bounded files inside the dedicated JARVIS workspace.",
        permission=Permission.READ,
        handler=workspace.search,
        argument_schema={"query": "string"},
        required_arguments=("query",),
    ))
    registry.register(ToolSpec(
        name="workspace.write_new",
        description="Create a new UTF-8 text file inside the workspace; never overwrite existing files.",
        permission=Permission.WRITE,
        handler=workspace.write_new_file,
        argument_schema={"path": "string", "content": "string"},
        required_arguments=("path", "content"),
    ))
