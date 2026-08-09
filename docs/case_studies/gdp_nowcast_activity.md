# Case Study: GDP Nowcast-Style Activity Assessment

## Research Brief

Produce a nowcast-style assessment of current U.S. growth conditions using
activity indicators available before final GDP releases.

## Agent Decision

- Workflow: nowcast-style activity assessment
- Topic: growth nowcasting
- Required series: `GDPC1`, `A261RX1Q020SBEA`, `INDPRO`, `RSAFS`, `HOUST`,
  `UNRATE`
- Required tools: `composite_activity_score`, `dynamic_factor_nowcast`,
  `gdp_gdi_discrepancy`, `make_line_chart`
- Required caveats: nowcast is not an official forecast, indicator weights are
  simplified

## Method

The workflow constructs a lightweight dynamic-factor activity signal from real
GDP, real GDI, industrial production, retail sales, housing starts, and
unemployment. Indicators are standardized, loadings are initialized from the
panel, and a scalar Kalman filter updates the latent activity factor when
ragged-edge releases arrive. The z-score composite remains in the manifest as a
transparent fallback.

The upgraded workflow explicitly compares real GDP and real GDI growth. In the
national accounts these are theoretically equivalent measures of aggregate
activity, but the expenditure and income sides can diverge materially in real
time. The GDP-GDI discrepancy is therefore reported as a measurement diagnostic
that helps the memo discuss whether a strong expenditure-side signal is
confirmed by income-side data.

## Outputs

- Report: [`examples/gdp_nowcast_activity/memos/gdp_nowcast_activity.md`](../../examples/gdp_nowcast_activity/memos/gdp_nowcast_activity.md)
- Chart: [`examples/gdp_nowcast_activity/charts/gdp_nowcast_activity.svg`](../../examples/gdp_nowcast_activity/charts/gdp_nowcast_activity.svg)
- Data manifest: [`examples/gdp_nowcast_activity/artifacts/data_manifest.json`](../../examples/gdp_nowcast_activity/artifacts/data_manifest.json)
- Tool trace: [`examples/gdp_nowcast_activity/artifacts/tool_trace.json`](../../examples/gdp_nowcast_activity/artifacts/tool_trace.json)

## What This Demonstrates

- The agent can separate an activity monitoring dashboard from an official
  forecast.
- The memo reports both expenditure-side GDP and income-side GDI information.
- The GDP-GDI discrepancy adds real-time measurement nuance to the nowcast
  narrative.

## Extensions

- Add BEA expenditure subcomponents and release-calendar discipline.
- Track GDP and GDI vintages through ALFRED-style real-time data.
- Backtest whether the dynamic factor, z-score fallback, or GDP-GDI gap predicts
  later revisions.
