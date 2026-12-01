from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jarvis_core.capabilities import register_safe_capabilities
from jarvis_core.config import JarvisConfig
from jarvis_core.memory import MemoryStore
from jarvis_core.security import Permission, SecurityPolicy
from jarvis_core.tools import ToolRegistry, ToolSpec


class SecurityPolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = SecurityPolicy()

    def test_read_is_allowed_without_confirmation(self) -> None:
        decision = self.policy.evaluate(Permission.READ)
        self.assertTrue(decision.allowed)
        self.assertFalse(decision.requires_confirmation)

    def test_write_requires_confirmation(self) -> None:
        decision = self.policy.evaluate(Permission.WRITE)
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_confirmation)

    def test_confirmed_write_is_allowed(self) -> None:
        self.assertTrue(self.policy.evaluate(Permission.WRITE, confirmed=True).allowed)

    def test_arbitrary_execution_is_denied_even_when_confirmed(self) -> None:
        decision = self.policy.evaluate(Permission.EXECUTE, confirmed=True)
        self.assertFalse(decision.allowed)


class ToolRegistryTests(unittest.TestCase):
    def test_read_tool_runs(self) -> None:
        registry = ToolRegistry()
        registry.register(ToolSpec("read.status", "Read status", Permission.READ, lambda: "ok"))
        result = registry.invoke("read.status")
        self.assertTrue(result.ok)
        self.assertEqual(result.value, "ok")

    def test_write_tool_cannot_be_authorized_through_public_registry(self) -> None:
        registry = ToolRegistry()
        registry.register(ToolSpec("write.note", "Write note", Permission.WRITE, lambda: "saved"))
        denied = registry.invoke("write.note")
        self.assertFalse(denied.ok)
        self.assertTrue(denied.requires_confirmation)
        also_denied = registry.invoke("write.note", confirmed=True)
        self.assertFalse(also_denied.ok)
        self.assertTrue(also_denied.requires_confirmation)

    def test_duplicate_tool_is_rejected(self) -> None:
        registry = ToolRegistry()
        spec = ToolSpec("read.status", "Read status", Permission.READ, lambda: "ok")
        registry.register(spec)
        with self.assertRaises(ValueError):
            registry.register(spec)


class MemoryStoreTests(unittest.TestCase):
    def test_explicit_memory_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = MemoryStore(Path(directory) / "memory.sqlite3")
            memory_id = store.remember("User prefers concise summaries")
            self.assertEqual(len(store.search("concise")), 1)
            self.assertTrue(store.forget(memory_id))
            self.assertEqual(store.search("concise"), [])


class ConfigTests(unittest.TestCase):
    def test_config_defaults_memory_off(self) -> None:
        config = JarvisConfig("JARVIS", Path(tempfile.gettempdir()), "INFO", None, None, False)
        self.assertFalse(config.memory_enabled)
        self.assertEqual(config.app_name, "JARVIS")


    def test_desktop_app_launch_is_registered_as_approval_gated(self):
        registry = ToolRegistry()
        register_safe_capabilities(registry)
        self.assertEqual(registry.get("apps.list").permission.value, "read")
        self.assertEqual(registry.get("apps.launch").permission.value, "external")
        # The public registry cannot launch an app, even if a caller claims confirmation.
        result = registry.invoke("apps.launch", confirmed=True, app_id="text-editor")
        self.assertFalse(result.ok)
        self.assertTrue(result.requires_confirmation)


if __name__ == "__main__":
    unittest.main()
