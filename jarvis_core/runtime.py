"""Application composition root for the JARVIS foundation."""
from __future__ import annotations

from dataclasses import dataclass

from . import __version__
from .config import JarvisConfig
from .logging_config import configure_logging
from .security import SecurityPolicy
from .tools import ToolRegistry


@dataclass(slots=True)
class RuntimeStatus:
    name: str
    version: str
    provider_configured: bool
    memory_enabled: bool
    registered_tools: int
    safe_mode: bool = True


class JarvisRuntime:
    def __init__(self, config: JarvisConfig | None = None) -> None:
        self.config = config or JarvisConfig.from_env()
        self.config.ensure_directories()
        self.logger = configure_logging(self.config.logs_dir, self.config.log_level)
        self.policy = SecurityPolicy()
        self.tools = ToolRegistry(self.policy)
        self.logger.info("JARVIS runtime initialized.")

    def status(self) -> RuntimeStatus:
        return RuntimeStatus(
            name=self.config.app_name,
            version=__version__,
            provider_configured=bool(self.config.provider and self.config.model),
            memory_enabled=self.config.memory_enabled,
            registered_tools=len(self.tools.describe()),
        )
