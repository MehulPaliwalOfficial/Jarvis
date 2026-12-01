from __future__ import annotations

import io
import unittest
from unittest.mock import patch

from jarvis_core.web_search import _normalise_result_url, search_web


class WebSearchTests(unittest.TestCase):
    def test_rejects_non_http_result_urls(self):
        self.assertEqual(_normalise_result_url("javascript:alert(1)"), "")
        self.assertEqual(_normalise_result_url("file:///etc/passwd"), "")

    def test_extracts_bounded_public_search_results(self):
        html = b"""
        <a class="result__a" href="https://example.com/page">Example Page</a>
        <a class="result__snippet">A short public result summary.</a>
        <div class="result__body"></div>
        """
        with patch("jarvis_core.web_search.urlopen", return_value=io.BytesIO(html)):
            results = search_web("example", limit=1)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["url"], "https://example.com/page")
        self.assertEqual(results[0]["title"], "Example Page")
        self.assertIn("short public", results[0]["snippet"])

    def test_rejects_empty_or_oversized_query(self):
        with self.assertRaises(ValueError):
            search_web(" ")
        with self.assertRaises(ValueError):
            search_web("x" * 301)


if __name__ == "__main__":
    unittest.main()
