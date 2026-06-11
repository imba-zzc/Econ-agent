import unittest

try:
    import numpy as np
    import statsmodels.api as sm
except Exception:  # pragma: no cover - exercised only when optional dev deps are absent.
    np = None
    sm = None

from econ_mcp_server.transforms import run_iv_2sls, run_ols, run_panel_fe_ols


@unittest.skipIf(sm is None, "statsmodels is required for econometrics benchmark tests")
class EconometricsAgainstStatsmodelsTests(unittest.TestCase):
    def assert_close(self, actual, expected, places=8):
        self.assertAlmostEqual(float(actual), float(expected), places=places)

    def test_ols_coefficients_and_classic_standard_errors_match_statsmodels(self):
        y = np.array([1.2, 2.1, 2.9, 4.4, 4.8, 6.2, 7.1, 7.7], dtype=float)
        x = np.array(
            [
                [0.0, 1.0],
                [1.0, 0.5],
                [2.0, 1.5],
                [3.0, 1.0],
                [4.0, 2.0],
                [5.0, 1.5],
                [6.0, 2.5],
                [7.0, 2.0],
            ],
            dtype=float,
        )

        local = run_ols(y=y.tolist(), x=x.tolist(), covariance_type="classic")
        reference = sm.OLS(y, sm.add_constant(x)).fit()

        self.assert_close(local["coefficients"]["intercept"], reference.params[0])
        self.assert_close(local["coefficients"]["x1"], reference.params[1])
        self.assert_close(local["coefficients"]["x2"], reference.params[2])
        self.assert_close(local["standard_errors"]["intercept"], reference.bse[0])
        self.assert_close(local["standard_errors"]["x1"], reference.bse[1])
        self.assert_close(local["standard_errors"]["x2"], reference.bse[2])

    def test_hac_standard_errors_match_statsmodels(self):
        y = np.array([1.0, 2.4, 2.9, 4.2, 5.1, 5.8, 7.0, 7.6], dtype=float)
        x = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0], dtype=float)

        local = run_ols(y=y.tolist(), x=x.tolist(), covariance_type="hac", hac_lags=2)
        reference = sm.OLS(y, sm.add_constant(x)).fit(
            cov_type="HAC",
            cov_kwds={"maxlags": 2, "use_correction": True},
        )

        self.assert_close(local["coefficients"]["intercept"], reference.params[0])
        self.assert_close(local["coefficients"]["x1"], reference.params[1])
        self.assert_close(local["standard_errors"]["intercept"], reference.bse[0], places=6)
        self.assert_close(local["standard_errors"]["x1"], reference.bse[1], places=6)

    def test_2sls_coefficients_match_statsmodels_two_stage_design(self):
        y = np.array([1.0, 1.4, 1.9, 2.2, 2.6, 3.1, 3.6, 3.9], dtype=float)
        endogenous = np.array([0.2, 0.4, 0.5, 0.7, 0.9, 1.1, 1.4, 1.6], dtype=float)
        instrument = np.array([0.1, 0.3, 0.6, 0.8, 1.0, 1.3, 1.5, 1.8], dtype=float)
        control = np.array([1.0, 1.1, 0.9, 1.2, 1.0, 1.3, 1.1, 1.4], dtype=float)

        local = run_iv_2sls(
            y=y.tolist(),
            endogenous_x=endogenous.tolist(),
            instruments=instrument.tolist(),
            controls=[[value] for value in control.tolist()],
            covariance_type="hac",
            hac_lags=1,
        )
        first_stage_design = np.column_stack([np.ones_like(instrument), instrument, control])
        first_stage = sm.OLS(endogenous, first_stage_design).fit(
            cov_type="HAC",
            cov_kwds={"maxlags": 1, "use_correction": True},
        )
        second_stage_design = np.column_stack([np.ones_like(y), first_stage.fittedvalues, control])
        second_stage = sm.OLS(y, second_stage_design).fit(
            cov_type="HAC",
            cov_kwds={"maxlags": 1, "use_correction": True},
        )

        self.assert_close(local["coefficients"]["intercept"], second_stage.params[0])
        self.assert_close(local["coefficients"]["endogenous_hat"], second_stage.params[1])
        self.assert_close(local["coefficients"]["c1"], second_stage.params[2])
        self.assert_close(local["standard_errors"]["endogenous_hat"], second_stage.bse[1], places=6)

    def test_panel_fixed_effects_coefficients_match_statsmodels_dummy_design(self):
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

        local = run_panel_fe_ols(
            rows=rows,
            y_column="response",
            x_columns=["shock"],
            entity_column="country",
            time_column="year",
        )

        y = np.array([row["response"] for row in rows], dtype=float)
        x_columns = []
        x_columns.append(np.ones(len(rows)))
        x_columns.append(np.array([row["shock"] for row in rows], dtype=float))
        for entity in entities[1:]:
            x_columns.append(np.array([1.0 if row["country"] == entity else 0.0 for row in rows]))
        for time in times[1:]:
            x_columns.append(np.array([1.0 if row["year"] == time else 0.0 for row in rows]))
        design = np.column_stack(x_columns)
        groups = np.array([row["country"] for row in rows])
        reference = sm.OLS(y, design).fit(
            cov_type="cluster",
            cov_kwds={"groups": groups, "use_correction": True},
        )

        self.assert_close(local["main_coefficients"]["shock"], reference.params[1])
        self.assert_close(local["standard_errors"]["shock"], reference.bse[1], places=6)


if __name__ == "__main__":
    unittest.main()
