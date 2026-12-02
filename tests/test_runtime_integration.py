from __future__ import annotations

import logging
import tempfile
import unittest
from pathlib import Path

from jarvis_core.config import JarvisConfig
from jarvis_core.runtime import JarvisRuntime


class RuntimeIntegrationTests(unittest.TestCase):
    def test_runtime_initializes_reminders_and_registers_capabilities(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = JarvisConfig(
                app_name="JARVIS",
                data_dir=root,
                log_level="CRITICAL",
                provider=None,
                model=None,
                memory_enabled=False,
            )
            logger = logging.getLogger("jarvis")
            try:
                runtime = JarvisRuntime(config=config)

                self.assertIsNotNone(runtime.reminders)
                names = {item["name"] for item in runtime.tools.describe()}
                self.assertTrue({
                    "reminders.list",
                    "reminders.due",
                    "reminders.add",
                    "reminders.complete",
                }.issubset(names))

                created = runtime.reminders.add(
                    "Integration check", "2099-01-01T09:00:00+05:30"
                )
                self.assertEqual(created["title"], "Integration check")
                self.assertEqual(runtime.reminders.list()[0]["id"], created["id"])
            finally:
                for handler in list(logger.handlers):
                    logger.removeHandler(handler)
                    handler.close()


if __name__ == "__main__":
    unittest.main()
