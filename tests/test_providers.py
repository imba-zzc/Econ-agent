import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from econ_mcp_server.providers import FredProvider, safe_get_series


METADATA = {
    "title": "Federal Funds Rate",
    "units": "Percent",
    "frequency": "Monthly",
    "seasonal_adjustment": "Not Seasonally Adjusted",
    "observations": [("2024-01-01", 5.33)],
}


class ProviderCacheTests(unittest.TestCase):
    def test_fred_provider_caches_live_series_payload(self):
        payload = {
            "source": "FRED",
            "series_id": "FEDFUNDS",
            "parameters": {},
            "observations": [{"date": "2024-01-01", "value": 5.33}],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_file = str(Path(tmpdir) / "cache.json")
            env = {
                "ECON_MCP_CACHE_FILE": cache_file,
                "ECON_MCP_RATE_LIMIT_SECONDS": "0",
            }
            with patch.dict(os.environ, env, clear=False):
                with patch("econ_mcp_server.providers.fred_get_series", return_value=payload) as fetch:
                    provider = FredProvider()
                    first = provider.get_series("FEDFUNDS", METADATA, "2024-01-01", "2024-12-31")
                    second = provider.get_series("FEDFUNDS", METADATA, "2024-01-01", "2024-12-31")

        self.assertEqual(fetch.call_count, 1)
        self.assertEqual(first.metadata.source, "live")
        self.assertEqual(second.metadata.source, "live_cache")
        self.assertEqual(second.observations[0].value, 5.33)

    def test_safe_get_series_includes_cache_status(self):
        payload = {
            "source": "FRED",
            "series_id": "FEDFUNDS",
            "parameters": {},
            "observations": [{"date": "2024-01-01", "value": 5.33}],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_file = str(Path(tmpdir) / "cache.json")
            env = {
                "ECON_MCP_CACHE_FILE": cache_file,
                "ECON_MCP_RATE_LIMIT_SECONDS": "0",
            }
            with patch.dict(os.environ, env, clear=False):
                with patch("econ_mcp_server.providers.fred_get_series", return_value=payload):
                    provider = FredProvider()
                    _result, event = safe_get_series(
                        provider,
                        provider,
                        "FEDFUNDS",
                        METADATA,
                        "2024-01-01",
                        "2024-12-31",
                    )

        self.assertEqual(event["status"], "ok")
        self.assertEqual(event["cache"]["status"], "stored")

    def test_fred_provider_honors_disable_cache_alias(self):
        payload = {
            "source": "FRED",
            "series_id": "FEDFUNDS",
            "parameters": {},
            "observations": [{"date": "2024-01-01", "value": 5.33}],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_file = str(Path(tmpdir) / "cache.json")
            env = {
                "ECON_MCP_CACHE_FILE": cache_file,
                "ECON_MCP_DISABLE_CACHE": "1",
                "ECON_MCP_RATE_LIMIT_SECONDS": "0",
            }
            with patch.dict(os.environ, env, clear=False):
                with patch("econ_mcp_server.providers.fred_get_series", return_value=payload) as fetch:
                    provider = FredProvider()
                    provider.get_series("FEDFUNDS", METADATA, "2024-01-01", "2024-12-31")
                    provider.get_series("FEDFUNDS", METADATA, "2024-01-01", "2024-12-31")

        self.assertEqual(fetch.call_count, 2)


if __name__ == "__main__":
    unittest.main()
