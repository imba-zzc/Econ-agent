---
name: macro-research
description: Use when conducting macroeconomic research with economic data, policy text, charts, citations, and reproducible research reports. This skill pairs with the Econ Research MCP server for data retrieval, transformations, charting, simple econometrics, and artifact saving.
---

# Macro Research

Use this workflow for macroeconomic research questions. Prefer deterministic MCP
tools for data retrieval, transformations, charts, and saved artifacts; use the
LLM for planning, synthesis, and writing.

## Core Workflow

1. Parse the full research brief. Preserve scope, sample period, geography, model
   preferences, identification constraints, and requested robustness checks.
2. Restate the research question in one sentence and list the binding
   constraints from the brief.
3. Classify the topic: inflation, labor market, monetary policy, growth,
   recession risk, policy-rule diagnostics, local-projection transmission,
   nowcasting, or data revisions.
4. Identify required data series and policy/document sources.
5. Call `route_economic_data` when geography, frequency, vintage, or source
   authority could change the best provider. Retrieve data through the Econ
   Research MCP tools.
6. Transform data with explicit units, frequency, seasonal adjustment, and
   vintage date where relevant.
7. Generate charts before writing conclusions.
8. Write a research report with Executive Summary, Bottom Line, Data and Sample,
   Method / Model Used, Method Execution Details, Estimand, Assumptions and
   Identification, Model Diagnostics, Evidence, Model Output, Interpretation,
   Robustness, Limitations, Next Steps, and Sources.
9. Validate the report for unsupported claims, missing series IDs, wrong units,
   and correlation-causation overreach.

## Required Standards

- Never invent economic data values, release dates, or citations.
- Do not discard details from a long research brief. If a requested part cannot be
  handled, state that limitation explicitly in the report.
- For every requested method, explain how it is applied: required inputs,
  transformations, calculation steps, interpretation of the output, and
  robustness checks.
- When using LP-IV or high-frequency identification, report the instrument,
  first-stage relevance, exclusion restriction, and whether the shock is an
  illustrative sample or a validated event-window series.
- When using structural NK/DSGE or TVP-SVAR diagnostics, separate model-implied
  structural results from reduced-form empirical estimates.
- Define the estimand or diagnostic object before interpreting the result.
- State the identification assumptions required for causal claims and whether
  the current workflow satisfies them.
- Report diagnostics such as aligned sample, controls, coefficient path,
  Durbin-Watson, ADF stationarity checks, R-squared, threshold status,
  component contributions, or sensitivity grid.
- For macro time-series regressions, prefer Newey-West/HAC standard errors or
  state clearly why only classical OLS standard errors are being shown.
- Avoid level-on-level time-series regressions when ADF diagnostics indicate
  unit-root risk, unless the report states a cointegration design.
- State whether data are latest-available or vintage-specific.
- Keep frequency conversions explicit.
- Use ALFRED/vintage data when the question concerns what was known at a past
  date or revisions.
- Use provider-native identifiers. Never invent an implicit cross-provider
  mapping; pass an explicit mapped fallback only when equivalence is defensible.
- Do not infer causality from correlations without identification.
- Save important outputs: report/memo, chart files, data manifest, tool trace,
  and run manifest. Verify the run manifest before presenting a result as
  reproducible or handing artifacts to another researcher.

## MCP Tool Pattern

Use these tool families when available:

- Data discovery: `fred_search_series`, `fred_get_metadata`
- Data routing: `route_economic_data`, `query_economic_data`
- Data retrieval: `fred_get_series`, `fred_get_vintage_series`,
  `bls_get_series`, `bea_get_data`, `world_bank_get_series`, `imf_get_series`,
  `oecd_get_series`, `eurostat_get_series`
- Policy text: `search_fed_communications`, `retrieve_fed_document`,
  `compare_policy_language`, `hawkish_dovish_index`,
  `finbert_policy_sentiment`, `textual_policy_surprise`
- Research methods: `list_research_methods`, `sahm_rule_indicator`,
  `composite_activity_score`, `policy_gap`, `forward_looking_policy_gap`,
  `time_varying_neutral_rate_policy_gap`, `nkpc_pressure_decomposition`,
  `estimate_nkpc_parameters`, `financial_conditions_leading_signal`,
  `communication_market_expectations_gap`, `transmission_channel_diagnostics`,
  `gdp_gdi_discrepancy`, `dynamic_factor_nowcast`, `local_projection_design`,
  `local_projection_iv_irf`, `structural_nk_dsge_solver`,
  `tvp_svar_stochastic_volatility_diagnostic`, `midas_bridge_design`,
  `umidas_bridge_estimate`
- Transformations: `compute_yoy`, `compute_mom_annualized`,
  `compute_moving_average`, `compute_z_score`, `merge_series`
- Analysis: `run_ols`, `run_iv_2sls`, `run_stationarity_test`, `run_panel_fe_ols`,
  `econometrics_engine_status`
- Artifacts: `make_line_chart`, `save_research_artifact`, `verify_research_run`
- Discovery: `list_data_sources`

## References

Read only the reference needed for the current task:

- `references/data_sources.md`: common series and provider choices
- `references/inflation_playbook.md`: CPI/PCE and disinflation workflow
- `references/labor_market_playbook.md`: payrolls, unemployment, JOLTS, wages
- `references/monetary_policy_playbook.md`: FOMC language and policy analysis
- `references/model_playbook.md`: model selection and research-method caveats
- `references/memo_template.md`: required memo structure
- `references/evaluation_rubric.md`: quality and eval checks

## Validation

For generated memos, run `scripts/validate_memo.py` when possible. Treat failures
as revision instructions before delivering the final answer.
