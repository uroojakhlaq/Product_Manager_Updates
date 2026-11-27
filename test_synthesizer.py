import unittest
from unittest.mock import patch
import synthesizer


class TestModelDiscoveryAndFallback(unittest.TestCase):
    def test_rank_available_models_orders_newest_best_first(self):
        mock_models = [
            {"name": "models/gemini-2.5-pro", "methods": ["generateContent"]},
            {"name": "models/gemini-2.5-flash-lite", "methods": ["generateContent"]},
            {"name": "models/gemini-2.5-flash-preview-09-2025", "methods": ["generateContent"]},
            {"name": "models/gemini-2.5-flash", "methods": ["generateContent"]},
            {"name": "models/gemini-3.6-flash", "methods": ["generateContent"]},
            {"name": "models/gemini-flash-latest", "methods": ["generateContent"]},
            {"name": "models/gemini-pro-latest", "methods": ["generateContent"]},
            {"name": "models/gemini-2.5-flash-tts", "methods": ["generateContent"]},
            {"name": "models/text-embedding-004", "methods": ["embedContent"]},
            {"name": "models/imagen-3.0-generate-002", "methods": ["predict"]},
            {"name": "models/gemini-4-hydrogen", "methods": ["generateContent"]},
            {"name": "models/gemini-4.0-pro", "methods": ["generateContent"]},
            {"name": "models/gemini-4.0-flash", "methods": ["generateContent"]},
            {"name": "models/gemma-3-27b-it", "methods": ["generateContent"]},
        ]

        ranked = synthesizer._rank_available_models(mock_models)

        self.assertEqual(
            ranked,
            [
                "gemini-4.0-pro",
                "gemini-4-hydrogen",
                "gemini-4.0-flash",
                "gemini-3.6-flash",
                "gemini-pro-latest",
                "gemini-flash-latest",
                "gemini-2.5-pro",
                "gemini-2.5-flash",
                "gemini-2.5-flash-preview-09-2025",
                "gemini-2.5-flash-lite",
                "gemma-3-27b-it",
            ],
        )

    @patch("synthesizer._fetch_available_models", return_value=[])
    def test_discover_latest_free_models_uses_static_fallbacks_when_api_empty(self, _mock_fetch):
        models = synthesizer.discover_latest_free_models("fake-key")
        self.assertEqual(
            models,
            ["gemini-flash-latest", "gemini-pro-latest", "gemini-2.5-flash", "gemini-flash-lite-latest"],
        )

    @patch("synthesizer.discover_latest_free_models", return_value=["gemini-4.0-pro", "gemini-4.0-flash"])
    @patch("synthesizer._generate_with_model")
    def test_synthesize_falls_back_through_paid_or_unavailable_to_working_free_model(self, mock_gen, mock_discover):
        # Primary fails, gemini-4.0-pro fails (e.g. 429/paid-only), gemini-4.0-flash succeeds
        mock_gen.side_effect = [None, None, "Synthesized Briefing"]
        articles = [{"title": "Test", "source": "Blog", "pillar": "PM", "link": "https://example.com", "published": "2026-11-27", "summary": "Summary"}]

        result = synthesizer.synthesize_with_gemini(articles, api_key="fake-key", model="gemini-old-deprecated")

        self.assertEqual(result, "Synthesized Briefing")
        self.assertEqual(mock_gen.call_count, 3)
        self.assertEqual(mock_gen.call_args_list[0][0][0], "gemini-old-deprecated")
        self.assertEqual(mock_gen.call_args_list[1][0][0], "gemini-4.0-pro")
        self.assertEqual(mock_gen.call_args_list[2][0][0], "gemini-4.0-flash")
        mock_discover.assert_called_once_with("fake-key")

    @patch("synthesizer._generate_with_model", return_value="Primary OK")
    @patch("synthesizer.discover_latest_free_models")
    def test_synthesize_skips_discovery_when_primary_succeeds(self, mock_discover, mock_gen):
        articles = [{"title": "Test", "source": "Blog", "pillar": "PM", "link": "https://example.com", "published": "2026-11-27", "summary": "Summary"}]

        result = synthesizer.synthesize_with_gemini(articles, api_key="fake-key", model="gemini-3.6-flash")

        self.assertEqual(result, "Primary OK")
        mock_discover.assert_not_called()


if __name__ == "__main__":
    unittest.main()
