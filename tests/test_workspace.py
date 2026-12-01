from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from jarvis_core.workspace import Workspace, WorkspaceError


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "workspace"
        self.workspace = Workspace(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_read_list_search_and_write_new_file(self):
        (self.root / "notes.txt").write_text("JARVIS workspace\nhello", encoding="utf-8")
        self.assertEqual(self.workspace.read_file("notes.txt"), "JARVIS workspace\nhello")
        self.assertEqual(self.workspace.search("hello")[0]["path"], "notes.txt")
        result = self.workspace.write_new_file("draft.txt", "safe draft")
        self.assertEqual(result["path"], "draft.txt")
        self.assertEqual((self.root / "draft.txt").read_text(encoding="utf-8"), "safe draft")
        self.assertIn("notes.txt", [item["name"] for item in self.workspace.list_files()])

    def test_rejects_absolute_and_parent_traversal(self):
        outside = Path(self.temp.name) / "outside.txt"
        outside.write_text("private", encoding="utf-8")
        for path in ("../outside.txt", str(outside), "folder/../../outside.txt"):
            with self.subTest(path=path), self.assertRaises(WorkspaceError):
                self.workspace.read_file(path)

    def test_rejects_overwrite_and_missing_parent(self):
        (self.root / "existing.txt").write_text("original", encoding="utf-8")
        with self.assertRaises(WorkspaceError):
            self.workspace.write_new_file("existing.txt", "replace")
        with self.assertRaises(WorkspaceError):
            self.workspace.write_new_file("missing/new.txt", "no")

    def test_rejects_symlink_escape(self):
        outside = Path(self.temp.name) / "outside.txt"
        outside.write_text("private", encoding="utf-8")
        link = self.root / "escape.txt"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks are unavailable on this platform.")
        with self.assertRaises(WorkspaceError):
            self.workspace.read_file("escape.txt")

    def test_read_size_limit(self):
        (self.root / "large.txt").write_text("x" * (256 * 1024 + 1), encoding="utf-8")
        with self.assertRaises(WorkspaceError):
            self.workspace.read_file("large.txt")


if __name__ == "__main__":
    unittest.main()
