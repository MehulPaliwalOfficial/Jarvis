import unittest
from jarvis_core.capabilities import register_safe_capabilities
from jarvis_core.tools import ToolRegistry

class SafeCapabilityTests(unittest.TestCase):
    def test_system_status_is_registered_as_read_only(self):
        registry = ToolRegistry()
        register_safe_capabilities(registry)
        result = registry.invoke("system.status")
        self.assertTrue(result.ok)
        self.assertIn("python_version", result.value)
        self.assertEqual(registry.get("system.status").permission.value, "read")

if __name__ == "__main__":
    unittest.main()
