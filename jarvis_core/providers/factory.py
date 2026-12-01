"""Select a provider from environment configuration."""
from __future__ import annotations

import os

from .base import ModelProvider, ProviderError
from .gemini import GeminiProvider
from .openai_compatible import OpenAICompatibleProvider


def create_provider(name: str | None = None, model: str | None = None) -> ModelProvider:
    selected = (name or os.getenv("JARVIS_PROVIDER") or "").strip().lower()
    if not selected:
        if os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
            selected = "gemini"
        elif os.getenv("OPENAI_API_KEY"):
            selected = "openai"
        else:
            raise ProviderError("No model provider configured. Set GEMINI_API_KEY or OPENAI_API_KEY.")

    if selected in {"openai", "openai-compatible", "local"}:
        chosen_model = model or os.getenv("JARVIS_MODEL") or "gpt-4o-mini"
        return OpenAICompatibleProvider(chosen_model)
    if selected in {"gemini", "google"}:
        chosen_model = model or os.getenv("JARVIS_MODEL") or "gemini-2.5-flash"
        return GeminiProvider(chosen_model)
    raise ProviderError(f"Unsupported provider '{selected}'. Choose openai or gemini.")
