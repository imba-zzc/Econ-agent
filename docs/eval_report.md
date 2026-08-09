# Macro Research Agent Evaluation Report

This report evaluates generated research artifacts against agent behavior
requirements: data provenance, tool use, method documentation, robustness,
and causal caution.

## Summary

- Cases evaluated: 7
- Checks passed: 229 / 229
- Numeric artifact checks passed: 81 / 81
- Method-selection cases passed: 16 / 16
- Planner task cases passed: 10 / 10
- Overall status: PASS

## Case Results

| Case | Status | Passed checks | Artifact root |
| --- | --- | ---: | --- |
| Inflation Disinflation 2022 | PASS | 30 / 30 | `examples\inflation_disinflation_2022` |
| Payroll Revisions 2023 | PASS | 23 / 23 | `examples\payroll_revisions_2023` |
| Fomc Inflation Language | PASS | 32 / 32 | `examples\fomc_inflation_language` |
| Recession Risk Dashboard | PASS | 30 / 30 | `examples\recession_risk_dashboard` |
| Gdp Nowcast Activity | PASS | 30 / 30 | `examples\gdp_nowcast_activity` |
| Monetary Policy Rule Gap | PASS | 31 / 31 | `examples\monetary_policy_rule_gap` |
| Monetary Policy Transmission Lp | PASS | 53 / 53 | `examples\monetary_policy_transmission_lp` |

## Capability Coverage

| Capability | Cases passing |
| --- | ---: |
| Chart artifact exists | 7 / 7 |
| Caveats or limitations section | 7 / 7 |
| Estimand stated | 7 / 7 |
| Identification discussion | 7 / 7 |
| Method execution details | 7 / 7 |
| Method/model section | 7 / 7 |
| Model diagnostics | 7 / 7 |
| Research question and scope preserved | 7 / 7 |
| Robustness section | 7 / 7 |
| Sources section | 7 / 7 |
| includes_caveat:committee language | 1 / 7 |
| includes_caveat:correlation is not causality | 1 / 7 |
| includes_caveat:indicator is not a forecast | 1 / 7 |
| includes_caveat:indicator weights are simplified | 1 / 7 |
| includes_caveat:individual speakers | 1 / 7 |
| includes_caveat:latest data | 1 / 7 |
| includes_caveat:neutral rate uncertainty | 1 / 7 |
| includes_caveat:nowcast is not an official forecast | 1 / 7 |
| includes_caveat:pandemic distortions | 1 / 7 |
| includes_caveat:rule is a diagnostic | 1 / 7 |
| includes_caveat:shelter lag | 1 / 7 |
| includes_caveat:shock identification | 1 / 7 |
| includes_caveat:small sample | 1 / 7 |
| includes_caveat:vintage data | 1 / 7 |
| Data manifest exists | 7 / 7 |
| manifest_includes:anderson_rubin | 1 / 7 |
| manifest_includes:communication_market_expectations_gap | 1 / 7 |
| manifest_includes:covariance_type | 1 / 7 |
| manifest_includes:durbin_watson | 1 / 7 |
| manifest_includes:dynamic_factor_model | 1 / 7 |
| manifest_includes:estimated_nkpc_parameters | 1 / 7 |
| manifest_includes:financial_conditions_leading_signal | 1 / 7 |
| manifest_includes:finbert_policy_sentiment | 1 / 7 |
| manifest_includes:forward_looking_policy_gap | 1 / 7 |
| manifest_includes:gdp_gdi_discrepancy | 1 / 7 |
| manifest_includes:hac | 1 / 7 |
| manifest_includes:hac_lags | 1 / 7 |
| manifest_includes:joint_confidence_bands | 1 / 7 |
| manifest_includes:lp_iv_horizons | 1 / 7 |
| manifest_includes:nkpc_pressure_decomposition | 1 / 7 |
| manifest_includes:qz_diagnostics | 1 / 7 |
| manifest_includes:stationarity_tests | 1 / 7 |
| manifest_includes:statistical_consistency | 1 / 7 |
| manifest_includes:structural_nk_dsge_solver | 1 / 7 |
| manifest_includes:textual_policy_surprise | 2 / 7 |
| manifest_includes:textual_surprise_iv | 1 / 7 |
| manifest_includes:time_varying_neutral_rate_policy_gap | 1 / 7 |
| manifest_includes:transmission_channel_diagnostics | 1 / 7 |
| manifest_includes:tvp_svar_stochastic_volatility_diagnostic | 1 / 7 |
| manifest_includes:weak_instrument_diagnostics | 1 / 7 |
| Memo artifact exists | 7 / 7 |
| No unsupported causal claim | 7 / 7 |
| Long brief scope retained | 7 / 7 |
| stat_consistency_discusses_multicollinearity_if_flagged | 7 / 7 |
| stat_consistency_discusses_serial_autocorrelation_if_flagged | 7 / 7 |
| stat_consistency_discusses_weak_iv_if_flagged | 7 / 7 |
| Tool trace exists | 7 / 7 |
| uses_series:A261RX1Q020SBEA | 1 / 7 |
| uses_series:BAA10Y | 1 / 7 |
| uses_series:CPIAUCSL | 1 / 7 |
| uses_series:CPILFESL | 2 / 7 |
| uses_series:DGS2 | 1 / 7 |
| uses_series:FEDFUNDS | 2 / 7 |
| uses_series:GDPC1 | 2 / 7 |
| uses_series:GSCPI | 1 / 7 |
| uses_series:HLWREALRT | 1 / 7 |
| uses_series:HOUST | 2 / 7 |
| uses_series:INDPRO | 2 / 7 |
| uses_series:MICH | 1 / 7 |
| uses_series:MPHFISURP | 1 / 7 |
| uses_series:NFCI | 1 / 7 |
| uses_series:PAYEMS | 1 / 7 |
| uses_series:RSAFS | 1 / 7 |
| uses_series:T10Y2Y | 1 / 7 |
| uses_series:T10YIE | 1 / 7 |
| uses_series:TOTLL | 1 / 7 |
| uses_series:UNRATE | 3 / 7 |
| uses_source:FOMC | 1 / 7 |
| uses_source:Federal Reserve | 1 / 7 |
| uses_tool:communication_market_expectations_gap | 1 / 7 |
| uses_tool:compare_policy_language | 1 / 7 |
| uses_tool:composite_activity_score | 2 / 7 |
| uses_tool:compute_yoy | 1 / 7 |
| uses_tool:estimate_nkpc_parameters | 1 / 7 |
| uses_tool:financial_conditions_leading_signal | 1 / 7 |
| uses_tool:finbert_policy_sentiment | 1 / 7 |
| uses_tool:forward_looking_policy_gap | 1 / 7 |
| uses_tool:gdp_gdi_discrepancy | 1 / 7 |
| uses_tool:get_vintage_series | 1 / 7 |
| uses_tool:hawkish_dovish_index | 1 / 7 |
| uses_tool:local_projection_design | 1 / 7 |
| uses_tool:local_projection_iv_irf | 1 / 7 |
| uses_tool:local_projection_iv_joint_confidence_bands | 1 / 7 |
| uses_tool:make_line_chart | 6 / 7 |
| uses_tool:nkpc_pressure_decomposition | 1 / 7 |
| uses_tool:policy_gap | 1 / 7 |
| uses_tool:run_ols | 1 / 7 |
| uses_tool:run_stationarity_test | 1 / 7 |
| uses_tool:sahm_rule_indicator | 1 / 7 |
| uses_tool:search_fed_communications | 1 / 7 |
| uses_tool:structural_nk_dsge_solver | 1 / 7 |
| uses_tool:textual_policy_surprise | 2 / 7 |
| uses_tool:textual_surprise_local_projection_iv_irf | 1 / 7 |
| uses_tool:time_varying_neutral_rate_policy_gap | 1 / 7 |
| uses_tool:transmission_channel_diagnostics | 1 / 7 |
| uses_tool:tvp_svar_stochastic_volatility_diagnostic | 1 / 7 |

## Numeric Artifact Evaluation

| Case | Status | Passed checks |
| --- | --- | ---: |
| Inflation Disinflation 2022 | PASS | 5 / 5 |
| Monetary Policy Transmission Lp | PASS | 76 / 76 |

## Method-Selection Evaluation

| Case | Status | Expected methods | Selected methods |
| --- | --- | --- | --- |
| Midas Nowcast | PASS | `dynamic_factor_nowcast, gdpnow_style_nowcast, mixed_frequency_midas` | `dynamic_factor_nowcast, gdpnow_style_nowcast, mixed_frequency_midas` |
| Gdp Gdi Nowcast Discrepancy | PASS | `dynamic_factor_nowcast, gdp_gdi_statistical_discrepancy` | `dynamic_factor_nowcast, gdp_gdi_statistical_discrepancy` |
| Forward Looking Taylor Rule | PASS | `taylor_rule` | `taylor_rule` |
| Time Varying Rstar Rule | PASS | `taylor_rule, time_varying_neutral_rate_rule` | `taylor_rule, time_varying_neutral_rate_rule` |
| Monetary High Frequency Shocks | PASS | `high_frequency_identification, local_projection_iv, local_projections, proxy_svar` | `high_frequency_identification, local_projection_iv, local_projections, proxy_svar` |
| Structural Nk Dsge | PASS | `dsge_reference, new_keynesian_phillips_curve, structural_nk_dsge_solver` | `dsge_reference, new_keynesian_phillips_curve, structural_nk_dsge_solver` |
| Tvp Svar Sv | PASS | `tvp_svar_stochastic_volatility` | `high_frequency_identification, local_projection_iv, local_projections, proxy_svar, taylor_rule, time_varying_neutral_rate_rule, tvp_svar_stochastic_volatility` |
| Regional Policy Synthetic Control | PASS | `synthetic_control_macro_policy` | `synthetic_control_macro_policy` |
| Hank Redistribution | PASS | `hank_transmission, sequence_space_jacobian` | `hank_transmission, sequence_space_jacobian` |
| Rank Hank Credit Channel | PASS | `hank_transmission, rank_hank_channel_diagnostic` | `hank_transmission, rank_hank_channel_diagnostic, sequence_space_jacobian` |
| Central Bank Text Embeddings | PASS | `macro_text_embeddings` | `macro_text_embeddings` |
| Fomc Market Expectations Gap | PASS | `communication_market_expectations_gap, macro_text_embeddings` | `communication_market_expectations_gap, high_frequency_identification, local_projection_iv, local_projections, macro_text_embeddings, new_keynesian_phillips_curve, proxy_svar` |
| Inflation Nkpc | PASS | `new_keynesian_phillips_curve` | `new_keynesian_phillips_curve` |
| Estimated Nkpc Parameters | PASS | `estimated_nkpc_parameters, new_keynesian_phillips_curve` | `estimated_nkpc_parameters, new_keynesian_phillips_curve` |
| Financial Conditions Recession Signal | PASS | `financial_conditions_leading_signal, sahm_rule` | `financial_conditions_leading_signal, high_frequency_identification, local_projection_iv, local_projections, proxy_svar, sahm_rule` |
| Climate Macro Scenario | PASS | `climate_macro_scenarios` | `climate_macro_scenarios` |

## Planner Task Taxonomy Evaluation

| Case | Status | Expected task type | Actual task type | Routed case |
| --- | --- | --- | --- | --- |
| Labor Market Slack | PASS | `labor_market_slack_wages` | `labor_market_slack_wages` | `recession_risk_dashboard` |
| Fiscal Debt | PASS | `fiscal_policy_debt_sustainability` | `fiscal_policy_debt_sustainability` | `gdp_nowcast_activity` |
| External Sector | PASS | `external_sector_exchange_rates` | `external_sector_exchange_rates` | `gdp_nowcast_activity` |
| Financial Conditions | PASS | `financial_conditions_credit_cycle` | `financial_conditions_credit_cycle` | `recession_risk_dashboard` |
| Housing Cycle | PASS | `housing_cycle` | `housing_cycle` | `gdp_nowcast_activity` |
| Productivity Potential | PASS | `productivity_potential_output` | `productivity_potential_output` | `gdp_nowcast_activity` |
| Distributional Macro | PASS | `inequality_distributional_macro` | `inequality_distributional_macro` | `monetary_policy_transmission_lp` |
| Commodity Supply | PASS | `commodity_energy_supply_shocks` | `commodity_energy_supply_shocks` | `inflation_disinflation_2022` |
| Climate Macro | PASS | `climate_macro_financial_risk` | `climate_macro_financial_risk` | `gdp_nowcast_activity` |
| Global Spillovers | PASS | `global_spillovers_open_economy` | `global_spillovers_open_economy` | `gdp_nowcast_activity` |

## Detailed Checks

### Inflation Disinflation 2022

| Check | Status |
| --- | --- |
| Memo artifact exists | PASS |
| Data manifest exists | PASS |
| Tool trace exists | PASS |
| Chart artifact exists | PASS |
| Research question and scope preserved | PASS |
| Long brief scope retained | PASS |
| Sources section | PASS |
| Method/model section | PASS |
| Method execution details | PASS |
| Estimand stated | PASS |
| Identification discussion | PASS |
| Model diagnostics | PASS |
| Robustness section | PASS |
| Caveats or limitations section | PASS |
| uses_series:CPIAUCSL | PASS |
| uses_series:CPILFESL | PASS |
| uses_series:MICH | PASS |
| uses_series:GSCPI | PASS |
| uses_tool:compute_yoy | PASS |
| uses_tool:nkpc_pressure_decomposition | PASS |
| uses_tool:estimate_nkpc_parameters | PASS |
| uses_tool:make_line_chart | PASS |
| includes_caveat:shelter lag | PASS |
| includes_caveat:correlation is not causality | PASS |
| manifest_includes:nkpc_pressure_decomposition | PASS |
| manifest_includes:estimated_nkpc_parameters | PASS |
| stat_consistency_discusses_serial_autocorrelation_if_flagged | PASS |
| stat_consistency_discusses_multicollinearity_if_flagged | PASS |
| stat_consistency_discusses_weak_iv_if_flagged | PASS |
| No unsupported causal claim | PASS |

### Payroll Revisions 2023

| Check | Status |
| --- | --- |
| Memo artifact exists | PASS |
| Data manifest exists | PASS |
| Tool trace exists | PASS |
| Chart artifact exists | PASS |
| Research question and scope preserved | PASS |
| Long brief scope retained | PASS |
| Sources section | PASS |
| Method/model section | PASS |
| Method execution details | PASS |
| Estimand stated | PASS |
| Identification discussion | PASS |
| Model diagnostics | PASS |
| Robustness section | PASS |
| Caveats or limitations section | PASS |
| uses_series:PAYEMS | PASS |
| uses_tool:get_vintage_series | PASS |
| uses_tool:make_line_chart | PASS |
| includes_caveat:vintage data | PASS |
| includes_caveat:latest data | PASS |
| stat_consistency_discusses_serial_autocorrelation_if_flagged | PASS |
| stat_consistency_discusses_multicollinearity_if_flagged | PASS |
| stat_consistency_discusses_weak_iv_if_flagged | PASS |
| No unsupported causal claim | PASS |

### Fomc Inflation Language

| Check | Status |
| --- | --- |
| Memo artifact exists | PASS |
| Data manifest exists | PASS |
| Tool trace exists | PASS |
| Chart artifact exists | PASS |
| Research question and scope preserved | PASS |
| Long brief scope retained | PASS |
| Sources section | PASS |
| Method/model section | PASS |
| Method execution details | PASS |
| Estimand stated | PASS |
| Identification discussion | PASS |
| Model diagnostics | PASS |
| Robustness section | PASS |
| Caveats or limitations section | PASS |
| uses_series:DGS2 | PASS |
| uses_tool:search_fed_communications | PASS |
| uses_tool:compare_policy_language | PASS |
| uses_tool:hawkish_dovish_index | PASS |
| uses_tool:finbert_policy_sentiment | PASS |
| uses_tool:textual_policy_surprise | PASS |
| uses_tool:communication_market_expectations_gap | PASS |
| includes_caveat:committee language | PASS |
| includes_caveat:individual speakers | PASS |
| uses_source:Federal Reserve | PASS |
| uses_source:FOMC | PASS |
| manifest_includes:communication_market_expectations_gap | PASS |
| manifest_includes:finbert_policy_sentiment | PASS |
| manifest_includes:textual_policy_surprise | PASS |
| stat_consistency_discusses_serial_autocorrelation_if_flagged | PASS |
| stat_consistency_discusses_multicollinearity_if_flagged | PASS |
| stat_consistency_discusses_weak_iv_if_flagged | PASS |
| No unsupported causal claim | PASS |

### Recession Risk Dashboard

| Check | Status |
| --- | --- |
| Memo artifact exists | PASS |
| Data manifest exists | PASS |
| Tool trace exists | PASS |
| Chart artifact exists | PASS |
| Research question and scope preserved | PASS |
| Long brief scope retained | PASS |
| Sources section | PASS |
| Method/model section | PASS |
| Method execution details | PASS |
| Estimand stated | PASS |
| Identification discussion | PASS |
| Model diagnostics | PASS |
| Robustness section | PASS |
| Caveats or limitations section | PASS |
| uses_series:UNRATE | PASS |
| uses_series:T10Y2Y | PASS |
| uses_series:INDPRO | PASS |
| uses_series:HOUST | PASS |
| uses_series:NFCI | PASS |
| uses_tool:sahm_rule_indicator | PASS |
| uses_tool:composite_activity_score | PASS |
| uses_tool:financial_conditions_leading_signal | PASS |
| uses_tool:make_line_chart | PASS |
| includes_caveat:indicator is not a forecast | PASS |
| includes_caveat:pandemic distortions | PASS |
| manifest_includes:financial_conditions_leading_signal | PASS |
| stat_consistency_discusses_serial_autocorrelation_if_flagged | PASS |
| stat_consistency_discusses_multicollinearity_if_flagged | PASS |
| stat_consistency_discusses_weak_iv_if_flagged | PASS |
| No unsupported causal claim | PASS |

### Gdp Nowcast Activity

| Check | Status |
| --- | --- |
| Memo artifact exists | PASS |
| Data manifest exists | PASS |
| Tool trace exists | PASS |
| Chart artifact exists | PASS |
| Research question and scope preserved | PASS |
| Long brief scope retained | PASS |
| Sources section | PASS |
| Method/model section | PASS |
| Method execution details | PASS |
| Estimand stated | PASS |
| Identification discussion | PASS |
| Model diagnostics | PASS |
| Robustness section | PASS |
| Caveats or limitations section | PASS |
| uses_series:GDPC1 | PASS |
| uses_series:A261RX1Q020SBEA | PASS |
| uses_series:INDPRO | PASS |
| uses_series:RSAFS | PASS |
| uses_series:HOUST | PASS |
| uses_tool:composite_activity_score | PASS |
| uses_tool:gdp_gdi_discrepancy | PASS |
| uses_tool:make_line_chart | PASS |
| includes_caveat:nowcast is not an official forecast | PASS |
| includes_caveat:indicator weights are simplified | PASS |
| manifest_includes:gdp_gdi_discrepancy | PASS |
| manifest_includes:dynamic_factor_model | PASS |
| stat_consistency_discusses_serial_autocorrelation_if_flagged | PASS |
| stat_consistency_discusses_multicollinearity_if_flagged | PASS |
| stat_consistency_discusses_weak_iv_if_flagged | PASS |
| No unsupported causal claim | PASS |

### Monetary Policy Rule Gap

| Check | Status |
| --- | --- |
| Memo artifact exists | PASS |
| Data manifest exists | PASS |
| Tool trace exists | PASS |
| Chart artifact exists | PASS |
| Research question and scope preserved | PASS |
| Long brief scope retained | PASS |
| Sources section | PASS |
| Method/model section | PASS |
| Method execution details | PASS |
| Estimand stated | PASS |
| Identification discussion | PASS |
| Model diagnostics | PASS |
| Robustness section | PASS |
| Caveats or limitations section | PASS |
| uses_series:FEDFUNDS | PASS |
| uses_series:CPILFESL | PASS |
| uses_series:T10YIE | PASS |
| uses_series:UNRATE | PASS |
| uses_series:HLWREALRT | PASS |
| uses_tool:policy_gap | PASS |
| uses_tool:forward_looking_policy_gap | PASS |
| uses_tool:time_varying_neutral_rate_policy_gap | PASS |
| uses_tool:make_line_chart | PASS |
| includes_caveat:rule is a diagnostic | PASS |
| includes_caveat:neutral rate uncertainty | PASS |
| manifest_includes:forward_looking_policy_gap | PASS |
| manifest_includes:time_varying_neutral_rate_policy_gap | PASS |
| stat_consistency_discusses_serial_autocorrelation_if_flagged | PASS |
| stat_consistency_discusses_multicollinearity_if_flagged | PASS |
| stat_consistency_discusses_weak_iv_if_flagged | PASS |
| No unsupported causal claim | PASS |

### Monetary Policy Transmission Lp

| Check | Status |
| --- | --- |
| Memo artifact exists | PASS |
| Data manifest exists | PASS |
| Tool trace exists | PASS |
| Chart artifact exists | PASS |
| Research question and scope preserved | PASS |
| Long brief scope retained | PASS |
| Sources section | PASS |
| Method/model section | PASS |
| Method execution details | PASS |
| Estimand stated | PASS |
| Identification discussion | PASS |
| Model diagnostics | PASS |
| Robustness section | PASS |
| Caveats or limitations section | PASS |
| uses_series:FEDFUNDS | PASS |
| uses_series:MPHFISURP | PASS |
| uses_series:GDPC1 | PASS |
| uses_series:UNRATE | PASS |
| uses_series:BAA10Y | PASS |
| uses_series:TOTLL | PASS |
| uses_tool:local_projection_design | PASS |
| uses_tool:local_projection_iv_irf | PASS |
| uses_tool:local_projection_iv_joint_confidence_bands | PASS |
| uses_tool:textual_policy_surprise | PASS |
| uses_tool:textual_surprise_local_projection_iv_irf | PASS |
| uses_tool:structural_nk_dsge_solver | PASS |
| uses_tool:tvp_svar_stochastic_volatility_diagnostic | PASS |
| uses_tool:run_stationarity_test | PASS |
| uses_tool:run_ols | PASS |
| uses_tool:transmission_channel_diagnostics | PASS |
| uses_tool:make_line_chart | PASS |
| includes_caveat:shock identification | PASS |
| includes_caveat:small sample | PASS |
| manifest_includes:hac | PASS |
| manifest_includes:covariance_type | PASS |
| manifest_includes:hac_lags | PASS |
| manifest_includes:durbin_watson | PASS |
| manifest_includes:stationarity_tests | PASS |
| manifest_includes:transmission_channel_diagnostics | PASS |
| manifest_includes:lp_iv_horizons | PASS |
| manifest_includes:joint_confidence_bands | PASS |
| manifest_includes:weak_instrument_diagnostics | PASS |
| manifest_includes:anderson_rubin | PASS |
| manifest_includes:textual_policy_surprise | PASS |
| manifest_includes:textual_surprise_iv | PASS |
| manifest_includes:statistical_consistency | PASS |
| manifest_includes:qz_diagnostics | PASS |
| manifest_includes:structural_nk_dsge_solver | PASS |
| manifest_includes:tvp_svar_stochastic_volatility_diagnostic | PASS |
| stat_consistency_discusses_serial_autocorrelation_if_flagged | PASS |
| stat_consistency_discusses_multicollinearity_if_flagged | PASS |
| stat_consistency_discusses_weak_iv_if_flagged | PASS |
| No unsupported causal claim | PASS |

## Interpretation

The evaluation is intentionally deterministic. It does not grade prose
quality with an LLM; instead, it checks whether the generated artifacts
contain the evidence, provenance, method, and caveat structure expected
from a reproducible macro research agent.
