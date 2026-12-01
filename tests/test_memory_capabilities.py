from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jarvis_core.approval import ApprovalStore, ToolExecutionService
from jarvis_core.capabilities import register_safe_capabilities
from jarvis_core.memory import MemoryStore
from jarvis_core.tools import ToolRegistry


class MemoryCapabilityTests(unittest.TestCase):
    def test_memory_write_and_forget_require_exact_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            memory = MemoryStore(root / "memory.sqlite3")
            registry = ToolRegistry()
            register_safe_capabilities(registry, root / "workspace", memory)
            approvals = ApprovalStore(root / "approvals.sqlite3")
            execution = ToolExecutionService(registry, approvals)

            denied = registry.invoke("memory.remember", content="test memory")
            self.assertFalse(denied.ok)
            self.assertTrue(denied.requires_confirmation)

            arguments = {"content": "test memory"}
            token = approvals.approve("memory.remember", arguments)
            saved = execution.execute("memory.remember", arguments, approval_token=token)
            self.assertTrue(saved.ok)
            memory_id = saved.value

            found = execution.execute("memory.search", {"query": "test memory"})
            self.assertTrue(found.ok)
            self.assertEqual(found.value[0]["id"], memory_id)

            delete_args = {"memory_id": memory_id}
            delete_token = approvals.approve("memory.forget", delete_args)
            deleted = execution.execute("memory.forget", delete_args, approval_token=delete_token)
            self.assertTrue(deleted.ok)
            self.assertEqual(memory.search("test memory"), [])


if __name__ == "__main__":
    unittest.main()
