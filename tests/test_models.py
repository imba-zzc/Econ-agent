import unittest

from econ_mcp_server.models import (
    communication_market_expectations_gap,
    composite_activity_score,
    dynamic_factor_nowcast,
    estimate_nkpc_parameters,
    financial_conditions_leading_signal,
    forward_looking_policy_gap,
    gdp_gdi_discrepancy,
    local_projection_design,
    local_projection_iv_irf,
    midas_bridge_design,
    nkpc_pressure_decomposition,
    policy_gap,
    sahm_rule_indicator,
    structural_nk_dsge_solver,
    time_varying_neutral_rate_policy_gap,
    transmission_channel_diagnostics,
    tvp_svar_stochastic_volatility_diagnostic,
    umidas_bridge_estimate,
)


class ModelTests(unittest.TestCase):
    def test_sahm_rule_indicator(self):
        observations = [
            {"date": f"2024-{month:02d}-01", "value": 3.5}
            for month in range(1, 13)
        ] + [
            {"date": "2025-01-01", "value": 4.1},
            {"date": "2025-02-01", "value": 4.2},
            {"date": "2025-03-01", "value": 4.3},
        ]

        result = sahm_rule_indicator(observations)

        self.assertTrue(result["signal"])

    def test_composite_activity_score(self):
        result = composite_activity_score(
            {
                "a": [{"date": "1", "value": 1}, {"date": "2", "value": 2}],
                "b": [{"date": "1", "value": 2}, {"date": "2", "value": 1}],
            },
            {"a": 1.0, "b": -1.0},
        )

        self.assertIsNotNone(result["score"])
        self.assertIn("dynamic_factor_model", result)

    def test_dynamic_factor_nowcast_handles_ragged_edge(self):
        result = dynamic_factor_nowcast(
            {
                "production": [
                    {"date": "2025-01-01", "value": 100.0},
                    {"date": "2025-02-01", "value": 101.0},
                    {"date": "2025-03-01", "value": 102.5},
                    {"date": "2025-04-01", "value": 103.0},
                ],
                "sales": [
                    {"date": "2025-01-01", "value": 50.0},
                    {"date": "2025-02-01", "value": 50.5},
                    {"date": "2025-03-01", "value": 51.5},
                ],
                "housing": [
                    {"date": "2025-01-01", "value": 1.1},
                    {"date": "2025-02-01", "value": 1.2},
                    {"date": "2025-04-01", "value": 1.3},
                ],
            },
            weights={"production": 1.0, "sales": 0.8, "housing": 0.5},
        )

        self.assertEqual(result["status"], "estimated")
        self.assertEqual(result["model_family"], "dynamic_factor_model_nowcast")
        self.assertTrue(result["factor_path"])
        self.assertTrue(result["ragged_edge"]["handles_missing_releases"])

    def test_policy_gap(self):
        result = policy_gap(
            [{"date": "2025-01-01", "value": 4.5}],
            [{"date": "2024-01-01", "value": 100}, {"date": "2025-01-01", "value": 103}],
            [{"date": "2025-01-01", "value": 4.0}],
        )

        self.assertIsNotNone(result["rule_rate"])
        self.assertIsNotNone(result["gap"])

    def test_forward_looking_policy_gap(self):
        result = forward_looking_policy_gap(
            actual_policy_rate=[
                {"date": "2025-01-01", "value": 4.5},
                {"date": "2025-04-01", "value": 4.25},
            ],
            expected_inflation_series=[{"date": "2025-04-01", "value": 2.3}],
            unemployment_series=[{"date": "2025-04-01", "value": 4.0}],
            smoothing_rho=0.85,
        )

        self.assertIsNotNone(result["target_rule_rate"])
        self.assertIsNotNone(result["smoothed_rule_rate"])
        self.assertLess(
            abs(result["smoothed_rule_rate"] - result["previous_policy_rate"]),
            abs(result["target_rule_rate"] - result["previous_policy_rate"]),
        )

    def test_time_varying_neutral_rate_policy_gap(self):
        result = time_varying_neutral_rate_policy_gap(
            actual_policy_rate=[
                {"date": "2025-01-01", "value": 4.5},
                {"date": "2025-04-01", "value": 4.25},
            ],
            expected_inflation_series=[{"date": "2025-04-01", "value": 2.3}],
            unemployment_series=[{"date": "2025-04-01", "value": 4.0}],
            neutral_real_rate_series=[{"date": "2025-04-01", "value": 1.1}],
        )

        self.assertEqual(result["model_family"], "time_varying_neutral_rate_policy_rule")
        self.assertEqual(result["neutral_real_rate"], 1.1)
        self.assertIsNotNone(result["ex_ante_real_rate_gap_vs_rstar"])

    def test_nkpc_pressure_decomposition(self):
        result = nkpc_pressure_decomposition(
            inflation_series=[
                {"date": "2024-01-01", "value": 100.0},
                {"date": "2025-01-01", "value": 103.0},
            ],
            expected_inflation_series=[{"date": "2025-01-01", "value": 2.5}],
            slack_series=[{"date": "2025-01-01", "value": 4.0}],
            supply_shock_series=[
                {"date": "2024-01-01", "value": -1.0},
                {"date": "2025-01-01", "value": 1.0},
            ],
        )

        self.assertEqual(result["model_family"], "reduced_form_nkpc_proxy")
        self.assertIn("expectations", result["components"])
        self.assertIsNotNone(result["nkpc_pressure"])

    def test_estimate_nkpc_parameters(self):
        result = estimate_nkpc_parameters(
            inflation_series=[
                {"date": "2021-01-01", "value": 100.0},
                {"date": "2022-01-01", "value": 104.0},
                {"date": "2023-01-01", "value": 107.0},
                {"date": "2024-01-01", "value": 110.0},
                {"date": "2025-01-01", "value": 113.0},
            ],
            expected_inflation_series=[
                {"date": "2022-01-01", "value": 3.0},
                {"date": "2023-01-01", "value": 2.8},
                {"date": "2024-01-01", "value": 2.5},
                {"date": "2025-01-01", "value": 2.4},
            ],
            slack_series=[
                {"date": "2022-01-01", "value": 3.9},
                {"date": "2023-01-01", "value": 4.0},
                {"date": "2024-01-01", "value": 4.1},
                {"date": "2025-01-01", "value": 4.2},
            ],
            supply_shock_series=[
                {"date": "2022-01-01", "value": 2.0},
                {"date": "2023-01-01", "value": 0.8},
                {"date": "2024-01-01", "value": -0.2},
                {"date": "2025-01-01", "value": -0.4},
            ],
        )

        self.assertEqual(result["model_family"], "estimated_reduced_form_nkpc")
        self.assertEqual(result["status"], "estimated")
        self.assertIn("beta_expectations", result["parameter_estimates"])

    def test_transmission_channel_diagnostics(self):
        result = transmission_channel_diagnostics(
            credit_spread_series=[
                {"date": "2024-01-01", "value": 1.6},
                {"date": "2025-01-01", "value": 2.2},
            ],
            bank_lending_series=[
                {"date": "2024-01-01", "value": 100.0},
                {"date": "2025-01-01", "value": 101.0},
            ],
            unemployment_series=[{"date": "2025-01-01", "value": 4.2}],
        )

        self.assertEqual(result["model_family"], "rank_hank_channel_diagnostic")
        self.assertIn("rank_channel", result)
        self.assertIn("hank_channels", result)

    def test_financial_conditions_leading_signal(self):
        result = financial_conditions_leading_signal(
            financial_conditions_series=[
                {"date": "2025-01-01", "value": -0.4},
                {"date": "2025-02-01", "value": -0.1},
                {"date": "2025-03-01", "value": 0.2},
            ],
            unemployment_series=[{"date": "2025-03-01", "value": 4.2}],
        )

        self.assertEqual(result["model_family"], "financial_conditions_leading_signal")
        self.assertTrue(result["leading_stress_signal"])

    def test_communication_market_expectations_gap(self):
        result = communication_market_expectations_gap(
            communication_shock_series=[
                {"date": "2024-01-01", "value": -0.2},
                {"date": "2024-06-01", "value": 0.4},
                {"date": "2024-12-01", "value": 0.1},
            ],
            market_expectation_series=[
                {"date": "2024-01-01", "value": 4.0},
                {"date": "2024-06-01", "value": 4.5},
                {"date": "2024-12-01", "value": 4.3},
            ],
        )

        self.assertEqual(result["model_family"], "communication_market_expectations_gap")
        self.assertEqual(result["status"], "estimated")
        self.assertIn("communication_minus_market_z", result["latest"])

    def test_gdp_gdi_discrepancy(self):
        result = gdp_gdi_discrepancy(
            real_gdp=[
                {"date": "2024-01-01", "value": 100.0},
                {"date": "2024-04-01", "value": 101.0},
            ],
            real_gdi=[
                {"date": "2024-01-01", "value": 100.0},
                {"date": "2024-04-01", "value": 100.2},
            ],
        )

        self.assertEqual(result["model_family"], "gdp_gdi_statistical_discrepancy")
        self.assertGreater(result["latest"]["gdp_minus_gdi"], 0)

    def test_local_projection_design(self):
        result = local_projection_design(y=[1, 2, 3], shock=[0, 1, 0], horizon=1)

        self.assertEqual(result["y"], [2, 3])
        self.assertEqual(len(result["x"]), 2)

    def test_local_projection_iv_irf(self):
        result = local_projection_iv_irf(
            y=[1.0, 1.4, 1.7, 1.6, 1.2, 0.9, 0.7],
            endogenous_shock=[0.1, 0.4, 0.2, -0.1, -0.3, -0.2, 0.0],
            instrument=[0.2, 0.5, 0.1, -0.2, -0.4, -0.1, 0.1],
            controls=[[1.0], [1.1], [1.2], [1.0], [0.9], [0.8], [0.7]],
            horizons=[1, 2],
        )

        self.assertEqual(result["model_family"], "local_projection_iv")
        self.assertEqual(result["status"], "estimated")
        self.assertEqual(len(result["horizons"]), 2)
        self.assertIn("first_stage_f_statistic", result["horizons"][0])
        self.assertIn("weak_instrument_diagnostics", result["horizons"][0])
        self.assertIn("anderson_rubin_test", result["horizons"][0])
        self.assertEqual(result["joint_confidence_bands"]["status"], "not_requested")

    def test_local_projection_iv_irf_joint_bands(self):
        result = local_projection_iv_irf(
            y=[1.0, 1.4, 1.7, 1.6, 1.2, 0.9, 0.7, 0.8],
            endogenous_shock=[0.1, 0.4, 0.2, -0.1, -0.3, -0.2, 0.0, 0.1],
            instrument=[0.2, 0.5, 0.1, -0.2, -0.4, -0.1, 0.1, 0.2],
            controls=[[1.0], [1.1], [1.2], [1.0], [0.9], [0.8], [0.7], [0.8]],
            horizons=[1],
            bootstrap_replications=3,
            bootstrap_seed=7,
        )

        self.assertIn(result["joint_confidence_bands"]["status"], {"estimated", "unavailable"})
        self.assertEqual(result["joint_confidence_bands"]["replications_requested"], 3)

    def test_structural_nk_dsge_solver(self):
        result = structural_nk_dsge_solver(horizons=4)

        self.assertEqual(result["model_family"], "structural_nk_dsge_solver")
        self.assertEqual(result["status"], "solved")
        self.assertTrue(result["determinacy"]["determinate_proxy"])
        self.assertLess(result["irf"][0]["output_gap"], 0.0)
        self.assertLess(result["irf"][0]["inflation"], 0.0)
        self.assertIn("qz_diagnostics", result)
        self.assertIn(result["qz_diagnostics"]["status"], {"estimated", "unavailable", "error"})

    def test_tvp_svar_stochastic_volatility_diagnostic(self):
        rows = [
            ("2023-01-01", 0.4, 2.0, 1.8),
            ("2023-04-01", 0.3, 1.8, 1.9),
            ("2023-07-01", 0.2, 1.5, 2.1),
            ("2023-10-01", 0.1, 1.4, 2.0),
            ("2024-01-01", 0.0, 1.2, 1.9),
            ("2024-04-01", -0.1, 1.0, 2.1),
            ("2024-07-01", -0.2, 0.8, 2.3),
            ("2024-10-01", -0.1, 0.9, 2.2),
        ]
        result = tvp_svar_stochastic_volatility_diagnostic(
            {
                "policy": [{"date": row[0], "value": row[1]} for row in rows],
                "growth": [{"date": row[0], "value": row[2]} for row in rows],
                "spread": [{"date": row[0], "value": row[3]} for row in rows],
            },
            window=5,
        )

        self.assertEqual(result["model_family"], "tvp_svar_stochastic_volatility")
        self.assertEqual(result["status"], "estimated_rolling_proxy")
        self.assertTrue(result["policy_to_activity_path"])

    def test_midas_bridge_design(self):
        low_frequency_y = [
            {"date": "2024-03-31", "value": 1.0},
            {"date": "2024-06-30", "value": 1.4},
            {"date": "2024-09-30", "value": 1.8},
        ]
        high_frequency_x = [
            {"date": "2024-01-31", "value": 10.0},
            {"date": "2024-02-29", "value": 11.0},
            {"date": "2024-03-31", "value": 12.0},
            {"date": "2024-04-30", "value": 13.0},
            {"date": "2024-05-31", "value": 14.0},
            {"date": "2024-06-30", "value": 15.0},
            {"date": "2024-07-31", "value": 16.0},
            {"date": "2024-08-31", "value": 17.0},
            {"date": "2024-09-30", "value": 18.0},
        ]

        result = midas_bridge_design(
            low_frequency_y=low_frequency_y,
            high_frequency_x=high_frequency_x,
            high_frequency_per_low=3,
            lags=2,
        )

        self.assertEqual(result["status"], "scaffold")
        self.assertEqual(result["columns"], ["x_lag_0", "x_lag_1"])
        self.assertEqual(result["x"][0], [12.0, 11.0])
        self.assertEqual(len(result["y"]), 3)

    def test_umidas_bridge_estimate(self):
        low_frequency_y = [
            {"date": "2024-03-31", "value": 1.0},
            {"date": "2024-06-30", "value": 1.4},
            {"date": "2024-09-30", "value": 1.8},
            {"date": "2024-12-31", "value": 2.5},
            {"date": "2025-03-31", "value": 2.8},
        ]
        high_frequency_x = [
            {"date": "2024-01-31", "value": 10.0},
            {"date": "2024-02-29", "value": 12.0},
            {"date": "2024-03-31", "value": 11.0},
            {"date": "2024-04-30", "value": 11.0},
            {"date": "2024-05-31", "value": 14.0},
            {"date": "2024-06-30", "value": 13.0},
            {"date": "2024-07-31", "value": 13.0},
            {"date": "2024-08-31", "value": 15.0},
            {"date": "2024-09-30", "value": 14.0},
            {"date": "2024-10-31", "value": 14.0},
            {"date": "2024-11-30", "value": 18.0},
            {"date": "2024-12-31", "value": 16.0},
            {"date": "2025-01-31", "value": 15.0},
            {"date": "2025-02-28", "value": 20.0},
            {"date": "2025-03-31", "value": 17.0},
        ]

        result = umidas_bridge_estimate(
            low_frequency_y=low_frequency_y,
            high_frequency_x=high_frequency_x,
            high_frequency_per_low=3,
            lags=2,
            covariance_type="classic",
        )

        self.assertEqual(result["status"], "implemented")
        self.assertEqual(result["model_family"], "U-MIDAS / unrestricted mixed-frequency bridge")
        self.assertIn("x_lag_0", result["lag_coefficients"])
        self.assertEqual(result["model"]["nobs"], 5)

    def test_umidas_bridge_regularized_and_almon(self):
        low_frequency_y = [
            {"date": "2024-03-31", "value": 1.0},
            {"date": "2024-06-30", "value": 1.4},
            {"date": "2024-09-30", "value": 1.8},
            {"date": "2024-12-31", "value": 2.5},
            {"date": "2025-03-31", "value": 2.8},
        ]
        high_frequency_x = [
            {"date": f"2024-{month:02d}-28", "value": 10.0 + month}
            for month in range(1, 13)
        ] + [
            {"date": "2025-01-28", "value": 23.0},
            {"date": "2025-02-28", "value": 24.0},
            {"date": "2025-03-28", "value": 25.0},
        ]

        ridge = umidas_bridge_estimate(
            low_frequency_y=low_frequency_y,
            high_frequency_x=high_frequency_x,
            high_frequency_per_low=3,
            lags=4,
            estimator="ridge",
            regularization_alpha=0.5,
        )
        lasso = umidas_bridge_estimate(
            low_frequency_y=low_frequency_y,
            high_frequency_x=high_frequency_x,
            high_frequency_per_low=3,
            lags=4,
            estimator="lasso",
            regularization_alpha=0.1,
            lasso_iterations=50,
        )
        almon = umidas_bridge_estimate(
            low_frequency_y=low_frequency_y,
            high_frequency_x=high_frequency_x,
            high_frequency_per_low=3,
            lags=4,
            estimator="almon",
            almon_degree=1,
        )

        self.assertEqual(ridge["estimator"], "ridge")
        self.assertTrue(ridge["regularization"]["enabled"])
        self.assertEqual(lasso["estimator"], "lasso")
        self.assertTrue(lasso["regularization"]["enabled"])
        self.assertEqual(almon["estimator"], "restricted_almon_polynomial")
        self.assertEqual(almon["restriction"]["degree"], 1)
        self.assertEqual(len(almon["lag_coefficients"]), 4)


if __name__ == "__main__":
    unittest.main()
