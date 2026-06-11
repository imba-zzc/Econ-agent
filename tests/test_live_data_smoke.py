import os
import unittest

from econ_mcp_server.data_sources import fred_get_series, fred_get_vintage_series


@unittest.skipUnless(os.environ.get("FRED_API_KEY"), "FRED_API_KEY is required for live smoke tests")
class LiveDataSmokeTests(unittest.TestCase):
    def test_fred_get_series_unrate(self):
        payload = fred_get_series(
            "UNRATE",
            observation_start="2024-01-01",
            observation_end="2024-03-01",
        )

        self.assertEqual(payload["source"], "FRED")
        self.assertEqual(payload["series_id"], "UNRATE")
        self.assertGreaterEqual(len(payload["observations"]), 1)
        self.assertIn("date", payload["observations"][0])

    def test_fred_get_vintage_series_payems(self):
        payload = fred_get_vintage_series(
            "PAYEMS",
            vintage_date="2024-04-01",
            observation_start="2023-01-01",
            observation_end="2023-03-01",
        )

        self.assertEqual(payload["series_id"], "PAYEMS")
        self.assertGreaterEqual(len(payload["observations"]), 1)
        self.assertEqual(payload["observations"][0]["realtime_start"], "2024-04-01")


if __name__ == "__main__":
    unittest.main()
