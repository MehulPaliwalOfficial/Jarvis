import unittest
from jarvis_core.security import Permission
from jarvis_core.tools import ToolRegistry, ToolSpec


class ToolRegistryBoundaryTests(unittest.TestCase):
    def test_public_registry_cannot_run_side_effecting_tool_even_when_confirmed(self):
        calls = []
        registry = ToolRegistry()
        registry.register(ToolSpec(
            "notes.write", "Write note", Permission.WRITE,
            lambda: calls.append("written"),
        ))
        result = registry.invoke("notes.write", confirmed=True)
        self.assertFalse(result.ok)
        self.assertTrue(result.requires_confirmation)
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
