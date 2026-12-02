"""Safe starter capabilities and a confined local workspace adapter."""
from __future__ import annotations

import platform
from pathlib import Path

from .app_control import AppController
from .security import Permission
from .tools import ToolRegistry, ToolSpec
from .workspace import Workspace
from .memory import MemoryStore
from .web_search import search_web
from .reminders import ReminderStore


def system_status() -> dict[str, str]:
    """Return non-sensitive runtime metadata; no process or account inventory."""
    return {
        "operating_system": platform.system(),
        "operating_system_release": platform.release(),
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
    }


def register_safe_capabilities(registry: ToolRegistry, workspace_root: Path | None = None, memory_store: MemoryStore | None = None, reminder_store: ReminderStore | None = None) -> None:
    workspace = Workspace(workspace_root or (Path.home() / ".jarvis" / "workspace"))
    apps = AppController()
    if memory_store is not None:
        registry.register(ToolSpec(
            name="memory.search",
            description="Search explicitly saved local memories for matching text.",
            permission=Permission.READ,
            handler=memory_store.search,
            argument_schema={"query": "string", "limit": "integer"},
            required_arguments=("query",),
        ))
        registry.register(ToolSpec(
            name="memory.remember",
            description="Save a memory only after the user approves the exact content.",
            permission=Permission.WRITE,
            handler=memory_store.remember,
            argument_schema={"content": "string"},
            required_arguments=("content",),
        ))
        registry.register(ToolSpec(
            name="memory.forget",
            description="Delete one saved memory by its numeric ID after user approval.",
            permission=Permission.WRITE,
            handler=memory_store.forget,
            argument_schema={"memory_id": "integer"},
            required_arguments=("memory_id",),
        ))
    if reminder_store is not None:
        registry.register(ToolSpec(
            name="reminders.list",
            description="List locally stored reminders; completed reminders are excluded by default.",
            permission=Permission.READ,
            handler=reminder_store.list,
            argument_schema={"include_completed": "boolean", "limit": "integer"},
        ))
        registry.register(ToolSpec(
            name="reminders.due",
            description="List reminders whose due time has passed; this does not send notifications.",
            permission=Permission.READ,
            handler=reminder_store.due,
            argument_schema={"limit": "integer"},
        ))
        registry.register(ToolSpec(
            name="reminders.add",
            description="Save a local reminder with an ISO-8601 due timestamp including timezone; requires approval.",
            permission=Permission.WRITE,
            handler=reminder_store.add,
            argument_schema={"title": "string", "due_at": "string"},
            required_arguments=("title", "due_at"),
        ))
        registry.register(ToolSpec(
            name="reminders.complete",
            description="Mark one local reminder complete; requires approval.",
            permission=Permission.WRITE,
            handler=reminder_store.complete,
            argument_schema={"reminder_id": "integer"},
            required_arguments=("reminder_id",),
        ))
    registry.register(ToolSpec(
        name="web.search",
        description="Search the public web read-only and return up to five titles, links, and snippets. Search terms are sent to DuckDuckGo.",
        permission=Permission.READ,
        handler=search_web,
        argument_schema={"query": "string", "limit": "integer"},
        required_arguments=("query",),
    ))
    registry.register(ToolSpec(
        name="system.status",
        description="Read basic operating-system and Python runtime information.",
        permission=Permission.READ,
        handler=system_status,
    ))
    registry.register(ToolSpec(
        name="apps.list",
        description="Discover availability of a fixed set of supported desktop applications.",
        permission=Permission.READ,
        handler=apps.list_apps,
    ))
    registry.register(ToolSpec(
        name="apps.launch",
        description="Launch one allowlisted desktop application by ID; never accepts a path or command arguments.",
        permission=Permission.EXTERNAL,
        handler=apps.launch,
        argument_schema={"app_id": "string"},
        required_arguments=("app_id",),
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
