from __future__ import annotations

import unittest


class DesktopImportTests(unittest.TestCase):
    def test_desktop_module_imports_without_starting_window(self):
        from jarvis_core.desktop import JarvisDesktop, main
        self.assertTrue(callable(main))
        self.assertTrue(callable(JarvisDesktop))

    def test_reminder_formatter_handles_empty_and_populated_lists(self):
        from jarvis_core.desktop import JarvisDesktop
        formatter = JarvisDesktop._format_reminders
        self.assertEqual(formatter(object.__new__(JarvisDesktop), []), "No active reminders.")
        message = formatter(object.__new__(JarvisDesktop), [
            {"id": 4, "title": "Submit assignment", "due_at": "2027-01-01T03:30:00+00:00"}
        ])
        self.assertIn("#4 — Submit assignment", message)
        self.assertIn("\\n", message)


if __name__ == "__main__":
    unittest.main()
