from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jarvis_core.chat import ChatService
from jarvis_core.conversations import ConversationStore
from jarvis_core.memory import MemoryStore
from jarvis_core.providers.base import ChatMessage


class FakeProvider:
    name = "fake"
    model = "test-model"

    def __init__(self, answer: str = "Hello. Failure is simulated only in tests.") -> None:
        self.answer = answer
        self.last_messages: list[ChatMessage] = []
        self.last_system_prompt = ""

    def generate(self, messages: list[ChatMessage], *, system_prompt: str) -> str:
        self.last_messages = messages
        self.last_system_prompt = system_prompt
        return self.answer


class ConversationStoreTests(unittest.TestCase):
    def test_session_history_is_isolated_and_ordered(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = ConversationStore(Path(directory) / "jarvis.db")
            store.append("session-a", "user", "First")
            store.append("session-a", "assistant", "Second")
            store.append("session-b", "user", "Other session")
            self.assertEqual([m.content for m in store.history("session-a")], ["First", "Second"])
            self.assertEqual([m.content for m in store.history("session-b")], ["Other session"])

    def test_session_id_validation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = ConversationStore(Path(directory) / "jarvis.db")
            with self.assertRaises(ValueError):
                store.history("../outside")

    def test_clear_only_removes_requested_session(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = ConversationStore(Path(directory) / "jarvis.db")
            store.append("one", "user", "Keep me separate")
            store.append("two", "user", "Other")
            self.assertEqual(store.clear("one"), 1)
            self.assertEqual(len(store.history("one")), 0)
            self.assertEqual(len(store.history("two")), 1)


class ChatServiceTests(unittest.TestCase):
    def test_chat_sends_context_and_persists_turn(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "jarvis.db"
            conversations = ConversationStore(path)
            provider = FakeProvider("A useful response")
            service = ChatService(provider, conversations)
            answer = service.respond("main", "Hello JARVIS")
            self.assertEqual(answer, "A useful response")
            self.assertEqual([m.role for m in conversations.history("main")], ["user", "assistant"])
            self.assertIn("untrusted", provider.last_system_prompt)

    def test_memory_is_not_injected_when_disabled(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "jarvis.db"
            memory = MemoryStore(path)
            memory.remember("Project codename is Orion")
            provider = FakeProvider()
            service = ChatService(provider, ConversationStore(path), memory, memory_enabled=False)
            service.respond("main", "Project codename")
            self.assertNotIn("Orion", provider.last_system_prompt)

    def test_memory_can_be_opted_in(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "jarvis.db"
            memory = MemoryStore(path)
            memory.remember("Project codename is Orion")
            provider = FakeProvider()
            service = ChatService(provider, ConversationStore(path), memory, memory_enabled=True)
            service.respond("main", "Project codename")
            self.assertIn("Orion", provider.last_system_prompt)


if __name__ == "__main__":
    unittest.main()
