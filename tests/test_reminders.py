from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from jarvis_core.approval import ApprovalStore, ToolExecutionService
from jarvis_core.capabilities import register_safe_capabilities
from jarvis_core.reminders import ReminderError, ReminderStore
from jarvis_core.security import SecurityPolicy
from jarvis_core.tools import ToolRegistry


class ReminderStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = ReminderStore(Path(self.temp.name) / "jarvis.sqlite3")

    def tearDown(self):
        self.temp.cleanup()

    def test_add_list_due_and_complete(self):
        self.store.add("Past task", "2020-01-01T12:00:00+00:00")
        future = self.store.add("Future task", "2099-01-01T12:00:00Z")
        due = self.store.due(now=datetime(2025, 1, 1, tzinfo=timezone.utc))
        self.assertEqual([item["title"] for item in due], ["Past task"])
        self.assertEqual(len(self.store.list()), 2)
        self.assertTrue(self.store.complete(due[0]["id"]))
        self.assertFalse(self.store.complete(due[0]["id"]))
        self.assertEqual([item["title"] for item in self.store.due(now=datetime(2025, 1, 1, tzinfo=timezone.utc))], [])
        self.assertEqual(future["title"], "Future task")

    def test_rejects_timezone_naive_due_time(self):
        with self.assertRaises(ReminderError):
            self.store.add("Task", "2027-01-01T09:00:00")

    def test_rejects_invalid_title_and_id(self):
        with self.assertRaises(ReminderError):
            self.store.add("  ", "2027-01-01T09:00:00Z")
        with self.assertRaises(ReminderError):
            self.store.complete(-1)

    def test_write_capabilities_require_exact_approval(self):
        registry = ToolRegistry(SecurityPolicy())
        register_safe_capabilities(registry, Path(self.temp.name) / "workspace",
                                   reminder_store=self.store)
        approvals = ApprovalStore(Path(self.temp.name) / "approvals.sqlite3")
        execution = ToolExecutionService(registry, approvals)
        args = {"title": "Submit assignment", "due_at": "2027-01-01T09:00:00+05:30"}
        denied = execution.execute("reminders.add", args)
        self.assertFalse(denied.ok)
        self.assertTrue(denied.requires_confirmation)
        token = approvals.approve("reminders.add", args)
        added = execution.execute("reminders.add", args, approval_token=token)
        self.assertTrue(added.ok)
        self.assertEqual(added.value["title"], "Submit assignment")


if __name__ == "__main__":
    unittest.main()
