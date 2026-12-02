from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from jarvis_core.app_control import AppControlError, AppController


class AppControllerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.executable = Path(self.temp.name) / "notepad.exe"
        self.executable.write_text("test executable", encoding="utf-8")
        self.popen = Mock()
        self.controller = AppController(
            which=lambda name: str(self.executable) if name == "notepad.exe" else None,
            popen=self.popen,
            trusted_roots=(Path(self.temp.name),),
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_catalog_only_reports_allowlisted_apps(self):
        apps = self.controller.list_apps()
        self.assertTrue(any(item["id"] == "text-editor" and item["available"] for item in apps))
        self.assertTrue(all("id" in item and "available" in item for item in apps))

    def test_launch_uses_absolute_executable_without_shell(self):
        result = self.controller.launch("text-editor")
        self.assertEqual(result["status"], "launch-requested")
        args, kwargs = self.popen.call_args
        self.assertEqual(args[0], [str(self.executable.resolve())])
        self.assertIs(kwargs["shell"], False)

    def test_unknown_app_id_is_rejected(self):
        with self.assertRaises(AppControlError):
            self.controller.launch("../../evil")
        self.popen.assert_not_called()

    def test_missing_app_is_not_launched(self):
        controller = AppController(which=lambda _: None, popen=self.popen, trusted_roots=(Path(self.temp.name),))
        with self.assertRaises(AppControlError):
            controller.launch("browser-edge")
        self.popen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
