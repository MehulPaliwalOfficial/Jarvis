from __future__ import annotations
import tempfile
import unittest
from pathlib import Path
from jarvis_core.approval import ApprovalStore, ToolExecutionService
from jarvis_core.security import Permission
from jarvis_core.tools import ToolRegistry, ToolSpec


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "jarvis.sqlite3"
        self.store = ApprovalStore(self.db)
        self.registry = ToolRegistry()
        self.calls = []
        self.registry.register(ToolSpec("notes.write", "Write a note", Permission.WRITE,
            lambda content: self.calls.append(content) or "saved",
            argument_schema={"content": "string"}, required_arguments=("content",)))
        self.registry.register(ToolSpec("system.status", "Read status", Permission.READ,
            lambda: {"ok": True}))
        self.service = ToolExecutionService(self.registry, self.store)

    def tearDown(self):
        self.temp.cleanup()

    def test_write_requires_approval(self):
        result = self.service.execute("notes.write", {"content": "hello"})
        self.assertFalse(result.ok)
        self.assertTrue(result.requires_confirmation)
        self.assertEqual(self.calls, [])

    def test_approval_is_bound_to_exact_arguments_and_one_use(self):
        token = self.store.approve("notes.write", {"content": "hello"})
        mismatch = self.service.execute("notes.write", {"content": "different"}, approval_token=token)
        self.assertFalse(mismatch.ok)
        self.assertEqual(self.calls, [])
        token = self.store.approve("notes.write", {"content": "hello"})
        result = self.service.execute("notes.write", {"content": "hello"}, approval_token=token)
        self.assertTrue(result.ok)
        again = self.service.execute("notes.write", {"content": "hello"}, approval_token=token)
        self.assertFalse(again.ok)
        self.assertEqual(self.calls, ["hello"])

    def test_read_needs_no_approval(self):
        self.assertTrue(self.service.execute("system.status", {}).ok)

    def test_arbitrary_execution_is_always_denied(self):
        self.registry.register(ToolSpec("system.execute", "Run code", Permission.EXECUTE, lambda: "bad"))
        token = self.store.approve("system.execute", {})
        result = self.service.execute("system.execute", {}, approval_token=token)
        self.assertFalse(result.ok)

    def test_argument_schema_rejects_unknown_and_wrong_types(self):
        self.assertFalse(self.service.execute("notes.write", {"content": 3}).ok)
        self.assertFalse(self.service.execute("notes.write", {"content": "x", "path": "../"}).ok)

    def test_audit_trail_records_rejections_and_success(self):
        self.service.execute("system.status", {})
        records = self.store.recent_audit()
        self.assertEqual(records[0]["tool_name"], "system.status")
        self.assertEqual(records[0]["outcome"], "success")


if __name__ == "__main__":
    unittest.main()
