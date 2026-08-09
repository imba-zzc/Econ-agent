import os
import unittest
from unittest.mock import patch

from econ_mcp_server.data_sources import EconDataError
from econ_mcp_server.provider_router import (
    query_economic_data,
    recommend_data_strategy,
    route_data_request,
)


class ProviderRouterTests(unittest.TestCase):
    def test_vintage_is_a_hard_alfred_constraint(self):
        with patch.dict(os.environ, {"FRED_API_KEY": "configured"}, clear=True):
            result = route_data_request(
                question="Reconstruct the real-time payroll vintage",
                indicator="PAYEMS",
                vintage_date="2023-06-01",
            )

        self.assertEqual(result["selected_provider"], "alfred")
        latest_only = [
            candidate
            for candidate in result["candidates"]
            if candidate["provider"] != "alfred"
        ]
        self.assertTrue(all(not candidate["executable"] for candidate in latest_only))

    def test_global_development_comparison_prefers_world_bank(self):
        with patch.dict(os.environ, {}, clear=True):
            result = route_data_request(
                question="Compare global poverty and development",
                indicator="SI.POV.DDAY",
                countries=["BRA", "IND"],
            )

        self.assertEqual(result["selected_provider"], "world_bank")

    def test_european_dataset_prefers_eurostat(self):
        result = route_data_request(
            question="Compare Germany and France in official European statistics",
            dataset="tec00115",
            filters={"geo": ["DE", "FR"]},
        )

        self.assertEqual(result["selected_provider"], "eurostat")

    def test_planning_strategy_infers_frequency_from_question(self):
        result = recommend_data_strategy("Track monthly U.S. inflation readings")

        self.assertEqual(result["primary_source"], "fred")
        self.assertEqual(result["inferred_constraints"]["frequency"], "monthly")

    def test_router_understands_chinese_provider_signals(self):
        result = recommend_data_strategy("比较德国与法国的欧元区季度统计")

        self.assertEqual(result["primary_source"], "eurostat")
        self.assertEqual(result["inferred_constraints"]["frequency"], "quarterly")

    def test_explicit_provider_reports_missing_provider_contract(self):
        with self.assertRaisesRegex(ValueError, "not executable"):
            route_data_request(
                question="Use OECD productivity data",
                requested_provider="oecd",
            )

    @patch("econ_mcp_server.provider_router._execute_provider")
    def test_only_explicitly_mapped_fallback_is_attempted(self, execute):
        execute.side_effect = [EconDataError("IMF unavailable"), {"provider": "world_bank"}]

        result = query_economic_data(
            question="Use IMF growth data",
            provider="imf",
            indicator="NGDP_RPCH",
            countries=["USA"],
            fallbacks=[{"provider": "world_bank", "indicator": "NY.GDP.MKTP.KD.ZG"}],
        )

        self.assertTrue(result["ok"])
        self.assertEqual([item["provider"] for item in result["attempts"]], ["imf", "world_bank"])
        self.assertEqual(execute.call_count, 2)

    @patch("econ_mcp_server.provider_router._execute_provider")
    def test_router_does_not_invent_an_implicit_fallback(self, execute):
        execute.side_effect = EconDataError("provider unavailable")

        result = query_economic_data(
            provider="world_bank",
            indicator="NY.GDP.MKTP.KD.ZG",
            countries=["USA"],
        )

        self.assertFalse(result["ok"])
        self.assertEqual(execute.call_count, 1)


if __name__ == "__main__":
    unittest.main()
