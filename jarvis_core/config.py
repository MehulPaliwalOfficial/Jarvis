"""Environment-driven configuration for the JARVIS runtime."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class JarvisConfig:
    app_name: str
    data_dir: Path
    log_level: str
    provider: str | None
    model: str | None
    memory_enabled: bool

    @classmethod
    def from_env(cls) -> "JarvisConfig":
        configured_home = os.getenv("JARVIS_HOME")
        data_dir = Path(configured_home).expanduser() if configured_home else Path.home() / ".jarvis"
        level = os.getenv("JARVIS_LOG_LEVEL", "INFO").upper()
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            level = "INFO"
        memory_value = os.getenv("JARVIS_MEMORY_ENABLED", "false").strip().lower()
        provider = os.getenv("JARVIS_PROVIDER") or None
        if provider is None:
            if os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
                provider = "gemini"
            elif os.getenv("OPENAI_API_KEY"):
                provider = "openai"
        return cls(
            app_name="JARVIS",
            data_dir=data_dir.resolve(),
            log_level=level,
            provider=provider,
            model=os.getenv("JARVIS_MODEL") or None,
            memory_enabled=memory_value in {"1", "true", "yes", "on"},
        )

    @property
    def logs_dir(self) -> Path:
        return self.data_dir / "logs"

    @property
    def database_path(self) -> Path:
        return self.data_dir / "jarvis.sqlite3"

    @property
    def workspace_dir(self) -> Path:
        configured = os.getenv("JARVIS_WORKSPACE")
        return (Path(configured).expanduser() if configured else self.data_dir / "workspace").resolve()

    def ensure_directories(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
