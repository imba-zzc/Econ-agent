# Case Study: Recession Risk Dashboard

## Research Brief

Assess current U.S. recession risk using labor-market deterioration,
yield-curve information, financial conditions, and real-activity indicators.

## Agent Decision

- Workflow: recession risk dashboard
- Topic: recession risk
- Required series: `UNRATE`, `T10Y2Y`, `INDPRO`, `HOUST`, `NFCI`
- Required tools: `sahm_rule_indicator`, `composite_activity_score`,
  `dynamic_factor_nowcast`, `financial_conditions_leading_signal`,
  `make_line_chart`
- Required caveats: indicator is not a forecast, pandemic distortions

## Method

The workflow combines a Sahm-rule-style unemployment deterioration signal,
yield-curve information, a real-activity factor with a z-score fallback, and an
NFCI financial conditions leading signal. The NFCI layer matters because credit
and market stress can tighten before unemployment and production data fully
deteriorate.

The dashboard is a monitoring framework, not a recession probability model.
Formal probabilities would require a probit, logit, or machine-learning model
with out-of-sample validation and real-time vintage discipline.

## Outputs

- Report: [`examples/recession_risk_dashboard/memos/recession_risk_dashboard.md`](../../examples/recession_risk_dashboard/memos/recession_risk_dashboard.md)
- Chart: [`examples/recession_risk_dashboard/charts/recession_risk_indicators.svg`](../../examples/recession_risk_dashboard/charts/recession_risk_indicators.svg)
- Data manifest: [`examples/recession_risk_dashboard/artifacts/data_manifest.json`](../../examples/recession_risk_dashboard/artifacts/data_manifest.json)
- Tool trace: [`examples/recession_risk_dashboard/artifacts/tool_trace.json`](../../examples/recession_risk_dashboard/artifacts/tool_trace.json)

## What This Demonstrates

- The agent can combine labor, financial, and real-side recession diagnostics.
- The report treats financial conditions as a leading signal rather than a
  coincident activity series.
- The memo avoids turning threshold indicators into unsupported forecasts.
- Manifest and trace files show the exact series and tools used.

## Extensions

- Add initial claims, real income, consumption, and credit spreads.
- Compare NFCI with ANFCI or a global financial conditions index.
- Estimate a recession probability model with vintage data.
- Backtest signal performance around NBER recession dates.
