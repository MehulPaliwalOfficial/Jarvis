"""OpenAI Chat Completions adapter (also suitable for compatible endpoints)."""
from __future__ import annotations

import os

from .base import ChatMessage, ProviderError
from .http import post_json


class OpenAICompatibleProvider:
    name = "openai"

    def __init__(self, model: str, api_key: str | None = None, base_url: str | None = None) -> None:
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        if not self.api_key:
            raise ProviderError("OPENAI_API_KEY is not configured.")

    def generate(self, messages: list[ChatMessage], *, system_prompt: str) -> str:
        conversation = [{"role": "system", "content": system_prompt}]
        conversation.extend({"role": item.role, "content": item.content} for item in messages)
        data = post_json(
            f"{self.base_url}/chat/completions",
            {"model": self.model, "messages": conversation, "temperature": 0.4},
            {"Authorization": f"Bearer {self.api_key}"},
        )
        try:
            answer = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise ProviderError("The OpenAI-compatible provider returned no assistant message.") from None
        if not isinstance(answer, str) or not answer.strip():
            raise ProviderError("The model returned an empty response.")
        return answer.strip()
