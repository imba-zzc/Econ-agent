import unittest

from econ_mcp_server.transforms import (
    HAS_NUMPY,
    compute_mom_annualized,
    compute_yoy,
    merge_series,
    run_iv_2sls,
    run_ols,
    run_panel_fe_ols,
    run_stationarity_test,
)


class TransformTests(unittest.TestCase):
    def test_compute_yoy(self):
        observations = [
            {"date": "2022-01-01", "value": 100},
            {"date": "2023-01-01", "value": 110},
            {"date": "2024-01-01", "value": 121},
        ]

        result = compute_yoy(observations)

        self.assertIsNone(result[0]["value"])
        self.assertAlmostEqual(result[1]["value"], 10.0)
        self.assertAlmostEqual(result[2]["value"], 10.0)

    def test_compute_mom_annualized(self):
        observations = [
            {"date": "2024-01-01", "value": 100},
            {"date": "2024-02-01", "value": 101},
        ]

        result = compute_mom_annualized(observations, periods_per_year=12)

        self.assertIsNone(result[0]["value"])
        self.assertAlmostEqual(result[1]["value"], ((1.01**12) - 1) * 100)

    def test_merge_series(self):
        result = merge_series(
            [
                {"name": "a", "observations": [{"date": "2024-01-01", "value": 1}]},
                {"name": "b", "observations": [{"date": "2024-01-01", "value": 2}]},
            ]
        )

        self.assertEqual(result, [{"date": "2024-01-01", "a": 1.0, "b": 2.0}])

    def test_run_ols(self):
        model = run_ols(y=[1, 3, 5, 7], x=[0, 1, 2, 3])

        self.assertAlmostEqual(model["coefficients"]["intercept"], 1.0)
        self.assertAlmostEqual(model["coefficients"]["x1"], 2.0)
        self.assertAlmostEqual(model["r_squared"], 1.0)
        self.assertEqual(model["covariance_type"], "classic")
        self.assertIn("durbin_watson", model)
        self.assertIsNone(model["durbin_watson"])
        self.assertIn("standard_errors", model)
        self.assertIn("confidence_intervals_95", model)
        self.assertAlmostEqual(model["standard_errors"]["x1"], 0.0)
        self.assertIn("linear_solver", model)
        self.assertIn("condition_number", model)
        self.assertIn("variance_inflation_factors", model)
        self.assertIn("diagnostic_flags", model)

    def test_run_ols_numpy_soft_fallback_handles_collinearity(self):
        if not HAS_NUMPY:
            self.skipTest("NumPy soft fallback is unavailable")

        model = run_ols(
            y=[1.0, 3.0, 5.0, 7.0],
            x=[[0.0, 0.0], [1.0, 1.0], [2.0, 2.0], [3.0, 3.0]],
        )

        self.assertEqual(model["linear_solver"], "numpy_lstsq_svd")
        self.assertTrue(model["condition_number"] is None or model["condition_number"] >= 1.0)
        self.assertTrue(model["diagnostic_flags"]["multicollinearity_risk"])

    def test_run_ols_durbin_watson(self):
        model = run_ols(y=[1.0, 2.2, 1.9, 4.1, 4.8], x=[0, 1, 2, 3, 4])

        residuals = model["residuals"]
        expected = sum(
            (residuals[index] - residuals[index - 1]) ** 2
            for index in range(1, len(residuals))
        ) / sum(residual**2 for residual in residuals)
        self.assertAlmostEqual(model["durbin_watson"], expected)

    def test_run_ols_hac_standard_errors(self):
        model = run_ols(
            y=[1.0, 2.4, 2.9, 4.2, 5.1, 5.8],
            x=[0, 1, 2, 3, 4, 5],
            covariance_type="hac",
            hac_lags=2,
        )

        self.assertEqual(model["covariance_type"], "hac_newey_west")
        self.assertEqual(model["hac_lags"], 2)
        self.assertIsNotNone(model["standard_errors"]["x1"])
        self.assertIsNotNone(model["confidence_intervals_95"]["x1"])
        self.assertIsNotNone(model["t_statistics"]["x1"])

    def test_run_iv_2sls(self):
        model = run_iv_2sls(
            y=[1.0, 1.4, 1.9, 2.2, 2.6, 3.1],
            endogenous_x=[0.2, 0.4, 0.5, 0.7, 0.9, 1.1],
            instruments=[0.1, 0.3, 0.6, 0.8, 1.0, 1.3],
            controls=[[1.0], [1.1], [0.9], [1.2], [1.0], [1.3]],
            covariance_type="hac",
            hac_lags=1,
        )

        self.assertEqual(model["estimator"], "2SLS")
        self.assertEqual(model["covariance_type"], "hac_newey_west")
        self.assertIn("endogenous_hat", model["coefficients"])
        self.assertIsNotNone(model["first_stage_f_statistic"])
        self.assertIn("first_stage_f_p_value", model)
        self.assertIn("weak_instrument_diagnostics", model)
        self.assertIn("anderson_rubin_test", model)
        self.assertIn("anderson_rubin_confidence_set_95", model)
        self.assertIn(model["anderson_rubin_test"]["status"], {"estimated", "unavailable"})

    def test_run_stationarity_test_optional_statsmodels(self):
        result = run_stationarity_test(
            values=[0.0, 1.0, -0.5, 0.4, -0.2, 0.3, -0.1, 0.2, -0.2, 0.1],
            maxlag=1,
            autolag=None,
        )

        self.assertIn(result["status"], {"estimated", "unavailable"})
        self.assertEqual(result["test"], "augmented_dickey_fuller")
        if result["status"] == "estimated":
            self.assertIn("p_value", result)
            self.assertIn("critical_values", result)
        else:
            self.assertIn("install", result)

    def test_run_panel_fe_ols_clustered_standard_errors(self):
        rows = []
        entities = ["A", "B", "C"]
        times = ["2020", "2021", "2022", "2023"]
        shocks = {
            ("A", "2020"): 0.2,
            ("A", "2021"): 0.5,
            ("A", "2022"): 0.1,
            ("A", "2023"): 0.7,
            ("B", "2020"): -0.1,
            ("B", "2021"): 0.2,
            ("B", "2022"): 0.4,
            ("B", "2023"): 0.0,
            ("C", "2020"): 0.3,
            ("C", "2021"): -0.2,
            ("C", "2022"): 0.6,
            ("C", "2023"): 0.4,
        }
        entity_effect = {"A": 0.0, "B": 1.0, "C": -0.5}
        time_effect = {"2020": 0.0, "2021": 0.4, "2022": -0.2, "2023": 0.3}
        for entity in entities:
            for time in times:
                shock = shocks[(entity, time)]
                rows.append(
                    {
                        "country": entity,
                        "year": time,
                        "shock": shock,
                        "response": 1.0 + 2.0 * shock + entity_effect[entity] + time_effect[time],
                    }
                )

        model = run_panel_fe_ols(
            rows=rows,
            y_column="response",
            x_columns=["shock"],
            entity_column="country",
            time_column="year",
        )

        self.assertEqual(model["covariance_type"], "clustered")
        self.assertEqual(model["cluster_column"], "country")
        self.assertEqual(model["cluster_count"], 3)
        self.assertAlmostEqual(model["main_coefficients"]["shock"], 2.0)
        self.assertIn("entity_fe:B", model["coefficients"])
        self.assertIn("time_fe:2023", model["coefficients"])


if __name__ == "__main__":
    unittest.main()
