import os
import unittest
from unittest.mock import patch

from econ_mcp_server.data_catalog import data_source_catalog


class DataCatalogTests(unittest.TestCase):
    def test_catalog_reports_readiness_without_secret_values(self):
        with patch.dict(os.environ, {"FRED_API_KEY": "secret-value"}, clear=True):
            catalog = data_source_catalog()

        sources = {source["id"]: source for source in catalog["sources"]}
        self.assertTrue(sources["fred"]["available"])
        self.assertTrue(sources["fred"]["credential_configured"])
        self.assertFalse(sources["bea"]["available"])
        self.assertNotIn("secret-value", str(catalog))

    def test_available_only_keeps_public_and_configured_sources(self):
        with patch.dict(os.environ, {}, clear=True):
            catalog = data_source_catalog(available_only=True)

        source_ids = {source["id"] for source in catalog["sources"]}
        self.assertIn("offline_sample", source_ids)
        self.assertIn("bls", source_ids)
        self.assertIn("world_bank", source_ids)
        self.assertIn("imf", source_ids)
        self.assertIn("oecd", source_ids)
        self.assertIn("eurostat", source_ids)
        self.assertIn("federal_reserve_policy", source_ids)
        self.assertNotIn("fred", source_ids)
        self.assertNotIn("bea", source_ids)


if __name__ == "__main__":
    unittest.main()
