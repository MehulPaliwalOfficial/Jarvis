from __future__ import annotations

import unittest

from jarvis_core.voice import VoiceService


class VoiceAdapterTests(unittest.TestCase):
    def test_voice_adapter_is_optional_and_import_safe(self):
        service = VoiceService()
        self.assertIsInstance(service.input_available, bool)
        self.assertIsInstance(service.output_available, bool)


if __name__ == "__main__":
    unittest.main()
