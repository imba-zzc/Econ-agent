import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from econ_mcp_server.data_sources import EconDataError
from econ_mcp_server.providers import SampleProvider
from econ_mcp_server.provenance import verify_run_manifest
from econ_mcp_server.workflows import CASES, plan_research, run_workflow
from econ_mcp_server.workflows.sample_data import SERIES


class WorkflowTests(unittest.TestCase):
    def test_planner_selects_fomc_case(self):
        plan = plan_research("How did FOMC inflation language change?")

        self.assertEqual(plan.case_id, "fomc_inflation_language")
        self.assertIn("primary_source", plan.data_strategy)

    def test_planner_attaches_vintage_aware_data_strategy(self):
        plan = plan_research("Analyze the real-time payroll vintage and revisions.")

        self.assertEqual(plan.data_strategy["primary_source"], "alfred")
        self.assertTrue(plan.data_strategy["vintage_required"])

    def test_forced_case_is_respected(self):
        plan = plan_research("What drove disinflation?", requested_case="monetary_policy_rule_gap")

        self.assertEqual(plan.case_id, "monetary_policy_rule_gap")

    def test_planner_selects_local_projection_transmission_case(self):
        plan = plan_research("Estimate monetary transmission with local projections and a policy shock.")

        self.assertEqual(plan.case_id, "monetary_policy_transmission_lp")
        self.assertIn("local_projection_design", plan.required_tools)
        self.assertIn("local_projection_iv_irf", plan.required_tools)
        self.assertIn("MPHFISURP", plan.required_series)

    def test_planner_includes_advanced_macro_diagnostics(self):
        inflation = plan_research("What drove disinflation?", requested_case="inflation_disinflation_2022")
        fomc = plan_research("Did FOMC language move market expectations?", requested_case="fomc_inflation_language")
        recession = plan_research("What do current indicators say about recession risk?", requested_case="recession_risk_dashboard")
        policy_rule = plan_research("Is policy restrictive under a time-varying r-star?", requested_case="monetary_policy_rule_gap")
        transmission = plan_research(
            "Estimate a New Keynesian DSGE and TVP-SVAR monetary policy shock with high-frequency instruments.",
        )

        self.assertIn("estimate_nkpc_parameters", inflation.required_tools)
        self.assertIn("communication_market_expectations_gap", fomc.required_tools)
        self.assertIn("DGS2", fomc.required_series)
        self.assertIn("financial_conditions_leading_signal", recession.required_tools)
        self.assertIn("NFCI", recession.required_series)
        self.assertIn("time_varying_neutral_rate_policy_gap", policy_rule.required_tools)
        self.assertIn("HLWREALRT", policy_rule.required_series)
        self.assertEqual(transmission.case_id, "monetary_policy_transmission_lp")
        self.assertIn("structural_nk_dsge_solver", transmission.required_tools)
        self.assertIn("tvp_svar_stochastic_volatility_diagnostic", transmission.required_tools)

    def test_planner_classifies_common_macro_task_types(self):
        cases = [
            (
                "How tight is the labor market using wages, vacancies, and participation?",
                "labor_market_slack_wages",
                "recession_risk_dashboard",
            ),
            (
                "Assess fiscal multiplier risk from a government spending stimulus and public debt.",
                "fiscal_policy_debt_sustainability",
                "gdp_nowcast_activity",
            ),
            (
                "How does dollar appreciation affect the trade balance and current account?",
                "external_sector_exchange_rates",
                "gdp_nowcast_activity",
            ),
            (
                "Are credit spreads and financial conditions signaling a credit cycle downturn?",
                "financial_conditions_credit_cycle",
                "recession_risk_dashboard",
            ),
            (
                "Do mortgage rates and housing starts imply a housing cycle slowdown?",
                "housing_cycle",
                "gdp_nowcast_activity",
            ),
            (
                "Estimate potential output and productivity growth after the pandemic.",
                "productivity_potential_output",
                "gdp_nowcast_activity",
            ),
            (
                "Study distributional monetary policy through household balance sheets and MPCs.",
                "inequality_distributional_macro",
                "monetary_policy_transmission_lp",
            ),
            (
                "Assess climate transition risk using NGFS scenarios and sector exposures.",
                "climate_macro_financial_risk",
                "gdp_nowcast_activity",
            ),
            (
                "Measure global spillovers from China growth to U.S. activity.",
                "global_spillovers_open_economy",
                "gdp_nowcast_activity",
            ),
        ]

        for question, task_type, routed_case in cases:
            with self.subTest(task_type=task_type):
                plan = plan_research(question)

                self.assertEqual(plan.task_type, task_type)
                self.assertEqual(plan.case_id, routed_case)
                self.assertTrue(plan.suggested_methods)
                self.assertTrue(plan.planner_notes)

    def test_forced_inflation_case_is_respected_for_long_briefs(self):
        plan = plan_research(
            "Assess disinflation and state where vintage data would matter.",
            requested_case="inflation_disinflation_2022",
        )

        self.assertEqual(plan.case_id, "inflation_disinflation_2022")
        self.assertEqual(plan.memo_slug, "us_disinflation_2022")

    def test_sample_provider_returns_manifest_metadata(self):
        result = SampleProvider().get_series("PAYEMS", SERIES["PAYEMS"], "2023-01-01", "2024-01-01")

        self.assertEqual(result.metadata.series_id, "PAYEMS")
        self.assertEqual(result.manifest_entry()["source"], "offline_sample")

    def test_live_fallback_is_recorded_in_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch(
                "econ_mcp_server.providers.fred_get_series",
                side_effect=EconDataError("simulated outage"),
            ):
                result = run_workflow(
                    question=CASES["recession_risk_dashboard"],
                    output_dir=Path(tmp),
                    case_id="recession_risk_dashboard",
                    live=True,
                )

            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))

            self.assertGreater(manifest["fallback_count"], 0)
            self.assertEqual(manifest["fallback_events"][0]["provider"], "FRED")
            self.assertIn("simulated outage", manifest["fallback_events"][0]["reason"])

    def test_strict_live_rejects_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch(
                "econ_mcp_server.providers.fred_get_series",
                side_effect=EconDataError("simulated outage"),
            ):
                with self.assertRaises(EconDataError):
                    run_workflow(
                        question=CASES["recession_risk_dashboard"],
                        output_dir=Path(tmp),
                        case_id="recession_risk_dashboard",
                        live=True,
                        strict_live=True,
                    )

    def test_run_each_workflow_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            for case_id, question in CASES.items():
                output_dir = Path(tmp) / case_id
                result = run_workflow(question=question, output_dir=output_dir, case_id=case_id)

                self.assertTrue(Path(result["memo"]).exists())
                self.assertTrue(Path(result["chart"]).exists())
                self.assertTrue(Path(result["manifest"]).exists())
                self.assertTrue(Path(result["trace"]).exists())
                self.assertTrue(Path(result["run_manifest"]).exists())
                self.assertEqual(len(result["run_id"]), 24)
                self.assertTrue(verify_run_manifest(result["run_manifest"])["ok"])

    def test_long_research_brief_is_preserved(self):
        question = """Research objective: Assess U.S. disinflation since 2022 with explicit attention to goods, shelter, and labor-market channels.

Scope: Use latest U.S. CPI component data from 2021 onward and state where vintage data would matter.

Method execution details:
1. Select CPI components as the accounting block and labor-market indicators as context.
2. Convert price indexes into year-over-year transformations.
3. Use Phillips-curve context only as correlational evidence.

Report requirements: include assumptions, identification limits, method/model details, robustness checks, limitations, and next steps."""
        with tempfile.TemporaryDirectory() as tmp:
            result = run_workflow(
                question=question,
                output_dir=Path(tmp),
                case_id="inflation_disinflation_2022",
            )

            memo = Path(result["memo"]).read_text(encoding="utf-8")
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))

            self.assertIn("## Research Question and Scope", memo)
            self.assertIn("Method execution details", memo)
            self.assertIn("Convert price indexes", memo)
            self.assertIn("Robustness Checks", memo)
            self.assertEqual(manifest["question"], question)


if __name__ == "__main__":
    unittest.main()
