"""Provider-neutral chat contracts."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class ChatMessage:
    role: str
    content: str


class ProviderError(RuntimeError):
    """A safe, user-displayable model provider failure."""


class ModelProvider(Protocol):
    name: str
    model: str

    def generate(self, messages: list[ChatMessage], *, system_prompt: str) -> str:
        """Return one assistant response for the supplied conversation."""
