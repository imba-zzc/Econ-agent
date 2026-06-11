import unittest

from econ_mcp_server.research_registry import list_research_methods


class ResearchRegistryTests(unittest.TestCase):
    def test_frontier_methods_are_registered(self):
        methods = list_research_methods()

        required = {
            "sequence_space_jacobian",
            "high_frequency_identification",
            "large_bayesian_var",
            "tvp_svar_stochastic_volatility",
            "macro_text_embeddings",
            "communication_market_expectations_gap",
            "financial_conditions_leading_signal",
            "time_varying_neutral_rate_rule",
            "estimated_nkpc_parameters",
            "local_projection_iv",
            "structural_nk_dsge_solver",
            "machine_learning_macro_forecasting",
            "synthetic_control_macro_policy",
            "distributional_national_accounts",
            "agent_based_macro",
            "climate_macro_scenarios",
        }

        self.assertTrue(required.issubset(methods))
        for method_id in required:
            self.assertIn("sources", methods[method_id])
            self.assertTrue(methods[method_id]["sources"])
            self.assertIn(methods[method_id]["status"], {"implemented", "scaffold", "reference"})
            self.assertIn("category", methods[method_id])
            self.assertIn("identification", methods[method_id])
            self.assertIn("required_data", methods[method_id])
            self.assertIn("next_step", methods[method_id])


if __name__ == "__main__":
    unittest.main()
