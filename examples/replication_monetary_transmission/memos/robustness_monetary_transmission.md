# Monetary Transmission Replication Robustness Notes

## Fixed Sample

- Observation window: 2021-01-01 to 2025-12-31
- Mode: offline_sample
- Fallback count: 0
- Aligned dates: 2023-04-01, 2023-07-01, 2023-10-01, 2024-01-01, 2024-04-01, 2024-07-01, 2024-10-01, 2025-01-01, 2025-04-01

## Estimation Checks

- OLS local-projection horizons estimated: 3
- LP-IV horizons estimated: 3
- HAC lags used by baseline LP: [1, 2, 3]
- Stationarity test statuses: {
  "annualized_real_gdp_growth": {
    "status": "estimated",
    "test": "augmented_dickey_fuller",
    "engine": "statsmodels",
    "null_hypothesis": "unit_root_nonstationary",
    "regression": "c",
    "autolag": null,
    "maxlag": 1,
    "adf_statistic": -5.3971518093698965,
    "p_value": 3.4341742810896464e-06,
    "used_lag": 1,
    "nobs": 7,
    "critical_values": {
      "1%": -4.9386902332361515,
      "5%": -3.477582857142857,
      "10%": -2.8438679591836733
    },
    "icbest": null,
    "conclusion": "reject_unit_root_at_5_percent",
    "interpretation": "Rejecting the unit-root null supports stationarity for this test specification; failure to reject is a warning against level-on-level time-series regressions without transformations or cointegration design."
  },
  "policy_rate_change": {
    "status": "estimated",
    "test": "augmented_dickey_fuller",
    "engine": "statsmodels",
    "null_hypothesis": "unit_root_nonstationary",
    "regression": "c",
    "autolag": null,
    "maxlag": 1,
    "adf_statistic": -1.3109710681143965,
    "p_value": 0.6241382092246442,
    "used_lag": 1,
    "nobs": 7,
    "critical_values": {
      "1%": -4.9386902332361515,
      "5%": -3.477582857142857,
      "10%": -2.8438679591836733
    },
    "icbest": null,
    "conclusion": "fail_to_reject_unit_root_at_5_percent",
    "interpretation": "Rejecting the unit-root null supports stationarity for this test specification; failure to reject is a warning against level-on-level time-series regressions without transformations or cointegration design."
  },
  "high_frequency_policy_surprise": {
    "status": "estimated",
    "test": "augmented_dickey_fuller",
    "engine": "statsmodels",
    "null_hypothesis": "unit_root_nonstationary",
    "regression": "c",
    "autolag": null,
    "maxlag": 1,
    "adf_statistic": -1.8889344620193484,
    "p_value": 0.33728446069922635,
    "used_lag": 1,
    "nobs": 7,
    "critical_values": {
      "1%": -4.9386902332361515,
      "5%": -3.477582857142857,
      "10%": -2.8438679591836733
    },
    "icbest": null,
    "conclusion": "fail_to_reject_unit_root_at_5_percent",
    "interpretation": "Rejecting the unit-root null supports stationarity for this test specification; failure to reject is a warning against level-on-level time-series regressions without transformations or cointegration design."
  },
  "fomc_textual_surprise": {
    "status": "estimated",
    "test": "augmented_dickey_fuller",
    "engine": "statsmodels",
    "null_hypothesis": "unit_root_nonstationary",
    "regression": "c",
    "autolag": null,
    "maxlag": 1,
    "adf_statistic": -1.013356273696804,
    "p_value": 0.7483617896887326,
    "used_lag": 1,
    "nobs": 7,
    "critical_values": {
      "1%": -4.9386902332361515,
      "5%": -3.477582857142857,
      "10%": -2.8438679591836733
    },
    "icbest": null,
    "conclusion": "fail_to_reject_unit_root_at_5_percent",
    "interpretation": "Rejecting the unit-root null supports stationarity for this test specification; failure to reject is a warning against level-on-level time-series regressions without transformations or cointegration design."
  }
}

## Required Upgrades Before Publication Use

- Replace `MPHFISURP` with validated fed funds futures, OIS, SOFR, or Treasury
  event-window surprises.
- Run lag-length and HAC-window sensitivity.
- Add bootstrap or joint confidence bands across horizons.
- Compare OLS LP, LP-IV, and a small VAR on the same sample.
- Re-run with real-time vintages for variables whose release timing affects the
  policy information set.
