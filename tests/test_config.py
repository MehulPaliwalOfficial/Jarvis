from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jarvis_core.config import JarvisConfig


class ConfigEnvironmentTests(unittest.TestCase):
    def test_defaults_are_local_and_memory_is_disabled(self):
        with tempfile.TemporaryDirectory() as home:
            expected_home = Path(home).resolve()
            with patch.object(Path, "home", return_value=expected_home):
                with patch.dict("os.environ", {}, clear=True):
                    config = JarvisConfig.from_env()
            self.assertEqual(config.data_dir, expected_home / ".jarvis")
            self.assertEqual(config.workspace_dir, expected_home / ".jarvis" / "workspace")
            self.assertFalse(config.memory_enabled)
            self.assertIsNone(config.provider)

    def test_provider_is_detected_from_available_key(self):
        with patch.dict("os.environ", {
            "GEMINI_API_KEY": "test-key",
            "JARVIS_HOME": str(Path.cwd()),
        }, clear=True):
            config = JarvisConfig.from_env()
        self.assertEqual(config.provider, "gemini")

    def test_explicit_provider_and_model_override_key_detection(self):
        with patch.dict("os.environ", {
            "GEMINI_API_KEY": "test-key",
            "JARVIS_PROVIDER": "openai",
            "JARVIS_MODEL": "test-model",
            "JARVIS_MEMORY_ENABLED": "yes",
            "JARVIS_HOME": str(Path.cwd()),
        }, clear=True):
            config = JarvisConfig.from_env()
        self.assertEqual(config.provider, "openai")
        self.assertEqual(config.model, "test-model")
        self.assertTrue(config.memory_enabled)

    def test_invalid_log_level_falls_back_to_info(self):
        with patch.dict("os.environ", {
            "JARVIS_LOG_LEVEL": "TRACE",
            "JARVIS_HOME": str(Path.cwd()),
        }, clear=True):
            config = JarvisConfig.from_env()
        self.assertEqual(config.log_level, "INFO")


if __name__ == "__main__":
    unittest.main()
