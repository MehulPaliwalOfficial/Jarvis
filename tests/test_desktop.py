from __future__ import annotations

import unittest


class DesktopImportTests(unittest.TestCase):
    def test_desktop_module_imports_without_starting_window(self):
        from jarvis_core.desktop import JarvisDesktop, main
        self.assertTrue(callable(main))
        self.assertTrue(callable(JarvisDesktop))


if __name__ == "__main__":
    unittest.main()
