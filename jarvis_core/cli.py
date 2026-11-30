"""Minimal conversational launcher for the JARVIS runtime."""
from __future__ import annotations

from dataclasses import asdict
import uuid

from .providers import create_provider
from .providers.base import ProviderError
from .runtime import JarvisRuntime


def main() -> int:
    runtime = JarvisRuntime()
    if runtime.provider is None:
        try:
            runtime.connect_provider(create_provider(runtime.config.provider, runtime.config.model))
        except ProviderError as exc:
            print(f"\nJARVIS: {exc}")
            print("Set JARVIS_PROVIDER and the matching API key, then launch again.")
            return 2

    session_id = uuid.uuid4().hex
    status = runtime.status()
    print(f"\n{status.name} v{status.version} | provider: {runtime.provider.name} | model: {runtime.provider.model}")
    print("Conversation is stored locally. Memory recall is opt-in.")
    print("Commands: /help, /status, /new, /quit")

    while True:
        try:
            user_text = input("\nYou > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nJARVIS session ended.")
            return 0
        if not user_text:
            continue
        command = user_text.lower()
        if command in {"/quit", "/exit"}:
            print("JARVIS session ended.")
            return 0
        if command == "/help":
            print("Chat normally. /status shows runtime details, /new starts a fresh session, /quit exits.")
            continue
        if command == "/status":
            for key, value in asdict(runtime.status()).items():
                print(f"{key}: {value}")
            continue
        if command == "/new":
            session_id = uuid.uuid4().hex
            print("Started a new conversation session.")
            continue
        try:
            answer = runtime.chat.respond(session_id, user_text)
            print(f"\nJARVIS > {answer}")
        except Exception as exc:
            runtime.logger.exception("Chat request failed")
            print(f"\nJARVIS > I couldn't complete that request: {exc}")
