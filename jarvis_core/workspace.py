"""Constrained local workspace operations; never access paths outside the workspace."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

MAX_READ_BYTES = 256 * 1024
MAX_WRITE_BYTES = 64 * 1024
MAX_LIST_ENTRIES = 100
MAX_SEARCH_FILES = 100
MAX_SEARCH_BYTES = 1024 * 1024


class WorkspaceError(ValueError):
    """A workspace request was invalid or exceeded a safety limit."""


class Workspace:
    def __init__(self, root: Path) -> None:
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _resolve(self, relative_path: str, *, allow_root: bool = False) -> Path:
        if not isinstance(relative_path, str) or not relative_path or len(relative_path) > 512:
            raise WorkspaceError("A relative workspace path is required.")
        candidate = Path(relative_path)
        if candidate.is_absolute() or any(part in {"..", ""} for part in candidate.parts):
            raise WorkspaceError("Absolute paths and parent-directory traversal are not allowed.")
        current = self.root
        for part in candidate.parts:
            if part in {".", ""}:
                continue
            current = current / part
            if current.is_symlink():
                raise WorkspaceError("Symbolic links are not allowed in workspace paths.")
        resolved = current.resolve()
        try:
            resolved.relative_to(self.root)
        except ValueError:
            raise WorkspaceError("Path escapes the JARVIS workspace.") from None
        if not allow_root and resolved == self.root:
            raise WorkspaceError("A file path is required.")
        return resolved

    def list_files(self, path: str = ".") -> list[dict[str, str]]:
        directory = self.root if path == "." else self._resolve(path)
        if directory.is_symlink() or not directory.is_dir():
            raise WorkspaceError("The requested workspace directory does not exist.")
        entries = []
        try:
            children = sorted(directory.iterdir(), key=lambda item: item.name.casefold())
            for item in children[:MAX_LIST_ENTRIES]:
                if item.is_symlink():
                    continue
                kind = "directory" if item.is_dir() else "file" if item.is_file() else "other"
                entries.append({"name": item.name, "type": kind})
        except OSError:
            raise WorkspaceError("The workspace directory could not be read.") from None
        return entries

    def read_file(self, path: str) -> str:
        target = self._resolve(path)
        if target.is_symlink() or not target.is_file():
            raise WorkspaceError("The requested workspace file does not exist.")
        try:
            if target.stat().st_size > MAX_READ_BYTES:
                raise WorkspaceError("File exceeds the 256 KiB read limit.")
            return target.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            raise WorkspaceError("Only UTF-8 text files can be read.") from None
        except OSError:
            raise WorkspaceError("The workspace file could not be read.") from None

    def search(self, query: str) -> list[dict[str, str]]:
        if not isinstance(query, str) or not query.strip() or len(query) > 200:
            raise WorkspaceError("Search text must contain 1-200 characters.")
        matches: list[dict[str, str]] = []
        inspected = 0
        count = 0
        for current, dirs, files in os.walk(self.root, followlinks=False):
            dirs[:] = sorted(d for d in dirs if not (Path(current) / d).is_symlink())
            for filename in sorted(files):
                target = Path(current) / filename
                if target.is_symlink() or not target.is_file():
                    continue
                count += 1
                if count > MAX_SEARCH_FILES:
                    return matches
                try:
                    size = target.stat().st_size
                    if size > MAX_READ_BYTES or inspected + size > MAX_SEARCH_BYTES:
                        continue
                    inspected += size
                    content = target.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    continue
                for line_number, line in enumerate(content.splitlines(), 1):
                    if query.casefold() in line.casefold():
                        matches.append({
                            "path": target.relative_to(self.root).as_posix(),
                            "line": str(line_number),
                            "preview": line[:240],
                        })
                        if len(matches) >= 50:
                            return matches
        return matches

    def write_new_file(self, path: str, content: str) -> dict[str, str]:
        target = self._resolve(path)
        if not isinstance(content, str) or len(content.encode("utf-8")) > MAX_WRITE_BYTES:
            raise WorkspaceError("New file content must be UTF-8 text no larger than 64 KiB.")
        if target.exists() or target.is_symlink():
            raise WorkspaceError("Files are never overwritten by this capability.")
        if not target.parent.is_dir():
            raise WorkspaceError("The parent directory must already exist inside the workspace.")
        # Exclusive creation prevents replacing a file that appears after validation.
        try:
            with target.open("x", encoding="utf-8", newline="") as handle:
                handle.write(content)
        except FileExistsError:
            raise WorkspaceError("Files are never overwritten by this capability.") from None
        except OSError:
            raise WorkspaceError("The new workspace file could not be created.") from None
        return {"path": target.relative_to(self.root).as_posix(), "bytes": str(target.stat().st_size)}
