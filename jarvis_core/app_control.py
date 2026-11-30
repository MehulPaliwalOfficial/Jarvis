"""Allowlisted desktop application discovery and launch without a shell."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Callable


# The model may choose an ID from this fixed catalogue, never an executable path.
APP_CATALOG: dict[str, tuple[str, ...]] = {
    "calculator": ("calc.exe", "gnome-calculator", "kcalc"),
    "text-editor": ("notepad.exe", "gedit", "kate"),
    "paint": ("mspaint.exe", "pinta"),
    "browser-edge": ("msedge.exe",),
    "browser-chrome": ("chrome.exe", "google-chrome", "chromium"),
    "browser-firefox": ("firefox.exe", "firefox"),
    "code-editor": ("code.exe", "code"),
}


class AppControlError(ValueError):
    """An app ID is unsupported or its approved executable is unavailable."""


class AppController:
    def __init__(
        self,
        *,
        which: Callable[[str], str | None] = shutil.which,
        popen: Callable[..., object] = subprocess.Popen,
        trusted_roots: tuple[Path, ...] | None = None,
    ) -> None:
        self._which = which
        self._popen = popen
        self._trusted_roots = trusted_roots if trusted_roots is not None else self._default_trusted_roots()

    @staticmethod
    def _default_trusted_roots() -> tuple[Path, ...]:
        if os.name == "nt":
            roots = [
                Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32",
                Path(os.environ.get("ProgramFiles", r"C:\Program Files")),
                Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")),
                Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "Programs",
            ]
        elif os.name == "darwin":
            roots = [Path("/Applications"), Path("/usr/bin"), Path("/opt/homebrew/bin")]
        else:
            roots = [Path("/usr/bin"), Path("/usr/local/bin"), Path("/bin"), Path("/snap/bin")]
        return tuple(root for root in roots if root.is_absolute())

    def _is_trusted(self, path: Path) -> bool:
        for root in self._trusted_roots:
            try:
                path.relative_to(root.resolve())
                return True
            except (ValueError, OSError):
                continue
        return False

    def _find(self, app_id: str) -> Path | None:
        names = APP_CATALOG.get(app_id)
        if names is None:
            raise AppControlError("That application is not in the JARVIS allowlist.")
        for name in names:
            located = self._which(name)
            if located:
                path = Path(located).expanduser()
                if path.is_absolute() and path.is_file():
                    resolved = path.resolve()
                    if self._is_trusted(resolved):
                        return resolved
        # Windows system applications are checked only in the canonical system directory.
        if os.name == "nt" and app_id in {"calculator", "text-editor", "paint"}:
            system_root = os.environ.get("SystemRoot", r"C:\\Windows")
            system_path = Path(system_root) / "System32" / names[0]
            if system_path.is_file():
                return system_path.resolve()
        return None

    def list_apps(self) -> list[dict[str, str | bool]]:
        results = []
        for app_id in sorted(APP_CATALOG):
            executable = self._find(app_id)
            results.append({
                "id": app_id,
                "available": executable is not None,
                "executable": executable.name if executable else "",
            })
        return results

    def launch(self, app_id: str) -> dict[str, str]:
        executable = self._find(app_id)
        if executable is None:
            raise AppControlError("The approved application is not installed or could not be located.")
        try:
            # No shell, no model-supplied path, and no user-supplied command arguments.
            self._popen(
                [str(executable)],
                shell=False,
                close_fds=True,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            raise AppControlError("The application could not be started.") from None
        return {"id": app_id, "executable": executable.name, "status": "launch-requested"}
