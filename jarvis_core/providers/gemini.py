"""Google Gemini generateContent adapter using the public REST API."""
from __future__ import annotations

import os
from urllib.parse import quote

from .base import ChatMessage, ProviderError
from .http import post_json


class GeminiProvider:
    name = "gemini"

    def __init__(self, model: str, api_key: str | None = None) -> None:
        self.model = model
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ProviderError("GEMINI_API_KEY is not configured.")

    def generate(self, messages: list[ChatMessage], *, system_prompt: str) -> str:
        contents = []
        for message in messages:
            role = "user" if message.role == "user" else "model"
            contents.append({"role": role, "parts": [{"text": message.content}]})
        if not contents or contents[-1]["role"] != "user":
            raise ProviderError("Gemini requests must end with a user message.")
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{quote(self.model, safe='')}:generateContent?key={quote(self.api_key, safe='')}"
        )
        data = post_json(
            url,
            {"systemInstruction": {"parts": [{"text": system_prompt}]}, "contents": contents},
            {},
        )
        try:
            parts = data["candidates"][0]["content"]["parts"]
            answer = "".join(part.get("text", "") for part in parts if isinstance(part, dict))
        except (KeyError, IndexError, TypeError):
            raise ProviderError("Gemini returned no assistant message. The response may have been blocked.") from None
        if not answer.strip():
            raise ProviderError("Gemini returned an empty response.")
        return answer.strip()
