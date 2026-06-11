import unittest

from econ_mcp_server.charts import make_line_chart_svg


class ChartTests(unittest.TestCase):
    def test_make_line_chart_svg(self):
        svg = make_line_chart_svg(
            {
                "CPI": [
                    {"date": "2024-01-01", "value": 100},
                    {"date": "2024-02-01", "value": 101},
                ]
            },
            title="Inflation Test",
        )

        self.assertIn("<svg", svg)
        self.assertIn("Inflation Test", svg)
        self.assertIn("CPI", svg)


if __name__ == "__main__":
    unittest.main()

