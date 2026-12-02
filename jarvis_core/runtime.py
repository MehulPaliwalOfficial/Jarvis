"""Application composition root for the JARVIS runtime."""
from __future__ import annotations

from dataclasses import dataclass

from . import __version__
from .approval import ApprovalStore, ToolExecutionService
from .capabilities import register_safe_capabilities
from .chat import ChatService
from .config import JarvisConfig
from .conversations import ConversationStore
from .logging_config import configure_logging
from .memory import MemoryStore
from .reminders import ReminderStore
from .planning import ActionPlanner
from .providers import create_provider
from .providers.base import ModelProvider, ProviderError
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
    def __init__(self, config: JarvisConfig | None = None, provider: ModelProvider | None = None) -> None:
        self.config = config or JarvisConfig.from_env()
        self.config.ensure_directories()
        self.logger = configure_logging(self.config.logs_dir, self.config.log_level)
        self.policy = SecurityPolicy()
        self.tools = ToolRegistry(self.policy)
        self.memory = MemoryStore(self.config.database_path)
        self.reminders = ReminderStore(self.config.database_path)
        register_safe_capabilities(
            self.tools, self.config.workspace_dir, self.memory, self.reminders
        )
        self.approvals = ApprovalStore(self.config.database_path)
        self.execution = ToolExecutionService(self.tools, self.approvals)
        self.conversations = ConversationStore(self.config.database_path)
        self.provider: ModelProvider | None = provider
        self.chat: ChatService | None = None
        self.planner: ActionPlanner | None = None
        if self.provider is None and self.config.provider:
            try:
                self.provider = create_provider(self.config.provider, self.config.model)
            except ProviderError as exc:
                self.logger.warning("Model provider unavailable: %s", exc)
        if self.provider is not None:
            self._connect_services()
        self.logger.info("JARVIS runtime initialized.")

    def _connect_services(self) -> None:
        if self.provider is None:
            return
        self.chat = ChatService(
            self.provider, self.conversations, self.memory,
            memory_enabled=self.config.memory_enabled,
        )
        self.planner = ActionPlanner(self.provider, self.tools)

    def connect_provider(self, provider: ModelProvider) -> None:
        self.provider = provider
        self._connect_services()
        self.logger.info("Model provider connected: %s (%s)", provider.name, provider.model)

    def status(self) -> RuntimeStatus:
        return RuntimeStatus(
            name=self.config.app_name,
            version=__version__,
            provider_configured=self.provider is not None,
            memory_enabled=self.config.memory_enabled,
            registered_tools=len(self.tools.describe()),
        )
