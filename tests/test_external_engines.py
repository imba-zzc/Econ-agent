import unittest

from econ_mcp_server.external_engines import optional_engine_status


class ExternalEngineTests(unittest.TestCase):
    def test_optional_engine_status_reports_packages(self):
        result = optional_engine_status()

        self.assertIn("statsmodels", result["engines"])
        self.assertIn("sentence_transformers", result["engines"])
        self.assertIn("large_bayesian_var", result["frontier_engine_paths"])
        self.assertIn("econometrics", result["install_examples"])


if __name__ == "__main__":
    unittest.main()
