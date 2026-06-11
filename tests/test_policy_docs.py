import unittest

from econ_mcp_server.policy_docs import (
    compare_policy_language,
    finbert_policy_sentiment,
    hawkish_dovish_index,
    textual_policy_surprise,
)


class PolicyDocsTests(unittest.TestCase):
    def test_compare_policy_language(self):
        result = compare_policy_language(
            documents=[
                {
                    "title": "Statement",
                    "url": "https://www.federalreserve.gov/example.htm",
                    "text": "Inflation remains elevated. Employment is solid.",
                }
            ],
            terms=["inflation", "employment"],
        )

        self.assertEqual(result["documents"][0]["counts"]["inflation"], 1)
        self.assertEqual(result["documents"][0]["counts"]["employment"], 1)

    def test_hawkish_dovish_index_lexical(self):
        result = hawkish_dovish_index(
            documents=[
                {
                    "title": "Statement",
                    "url": "https://www.federalreserve.gov/example.htm",
                    "date": "2025-01-29",
                    "text": "Inflation remains elevated and policy may stay restrictive.",
                },
                {
                    "title": "Minutes",
                    "url": "https://www.federalreserve.gov/minutes.htm",
                    "date": "2025-03-19",
                    "text": "Unemployment risks and weaker growth support accommodation.",
                },
            ]
        )

        self.assertGreater(result["documents"][0]["hawkish_dovish_index"], 0)
        self.assertLess(result["documents"][1]["hawkish_dovish_index"], 0)
        self.assertEqual(len(result["shock_series"]), 2)
        self.assertEqual(result["embedding"]["status"], "not_used")

    def test_finbert_policy_sentiment_fallback(self):
        result = finbert_policy_sentiment(
            documents=[
                {
                    "title": "Statement",
                    "url": "https://www.federalreserve.gov/example.htm",
                    "date": "2025-01-29",
                    "text": "Inflation remains elevated. The labor market is softening.",
                }
            ],
            local_files_only=True,
        )

        self.assertIn(result["model"]["status"], {"ok", "fallback"})
        self.assertEqual(len(result["documents"]), 1)
        self.assertIn("hawkish", result["documents"][0]["probabilities"])
        self.assertEqual(len(result["shock_series"]), 1)

    def test_textual_policy_surprise(self):
        result = textual_policy_surprise(
            documents=[
                {
                    "title": "Statement 1",
                    "url": "https://www.federalreserve.gov/example1.htm",
                    "date": "2025-01-29",
                    "text": "Inflation remains elevated and policy is restrictive.",
                },
                {
                    "title": "Statement 2",
                    "url": "https://www.federalreserve.gov/example2.htm",
                    "date": "2025-03-19",
                    "text": "Growth is weaker and downside risks support accommodation.",
                },
            ]
        )

        self.assertEqual(len(result["surprise_series"]), 2)
        self.assertEqual(result["surprise_series"][0]["value"], 0.0)
        self.assertGreaterEqual(result["surprise_series"][1]["value"], 0.0)
        self.assertIn(result["embedding"]["status"], {"not_used", "fallback", "ok"})


if __name__ == "__main__":
    unittest.main()
