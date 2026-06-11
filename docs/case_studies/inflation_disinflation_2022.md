# Case Study: U.S. Disinflation Since 2022

## Research Brief

Assess the main drivers of U.S. disinflation since 2022 and distinguish goods
disinflation, shelter lags, and labor-market cooling.

## Agent Decision

- Workflow: inflation decomposition
- Topic: inflation
- Required series: `CPIAUCSL`, `CPILFESL`, `CUSR0000SAH1`, `CUSR0000SACL1E`,
  `UNRATE`, `CES0500000003`, `MICH`, `GSCPI`
- Required tools: `get_series`, `compute_yoy`, `nkpc_pressure_decomposition`,
  `estimate_nkpc_parameters`, `make_line_chart`
- Required caveats: shelter lag, correlation is not causality

## Method

The workflow treats CPI components as accounting evidence. It transforms CPI
component indexes into year-over-year inflation rates, compares the timing and
persistence of core goods and shelter inflation, and uses unemployment and wage
growth as context for services inflation pressure. The upgraded workflow adds a
reduced-form NKPC proxy decomposition using inflation expectations, labor-market
slack, and global supply-chain pressure, then estimates the aligned
reduced-form NKPC parameters beta, kappa, and theta with OLS/HAC diagnostics.

The method is intentionally descriptive. It identifies which components moved
first and which remained sticky, but it does not claim that labor-market cooling
caused disinflation without an identification strategy. The NKPC proxy helps
separate anchored expectations from cost-push normalization. The estimated
coefficients make the Phillips-curve discussion less hard-coded, but they are
still reduced-form sample estimates rather than a fully structural NKPC.

## Outputs

- Report: [`examples/inflation_disinflation_2022/memos/us_disinflation_2022.md`](../../examples/inflation_disinflation_2022/memos/us_disinflation_2022.md)
- Chart: [`examples/inflation_disinflation_2022/charts/inflation_components.svg`](../../examples/inflation_disinflation_2022/charts/inflation_components.svg)
- Data manifest: [`examples/inflation_disinflation_2022/artifacts/data_manifest.json`](../../examples/inflation_disinflation_2022/artifacts/data_manifest.json)
- Tool trace: [`examples/inflation_disinflation_2022/artifacts/tool_trace.json`](../../examples/inflation_disinflation_2022/artifacts/tool_trace.json)

## What This Demonstrates

- The agent can map a broad macro question to specific official data series.
- The report preserves the user's detailed research brief.
- The chart and manifest make the evidence inspectable.
- The manifest records estimated NKPC coefficients, HAC covariance, sample
  alignment, and Durbin-Watson diagnostics.
- The caveats prevent an accounting decomposition from becoming an unsupported
  causal claim.

## Extensions

- Add BEA PCE components for a Fed-preferred inflation gauge.
- Add market-rent indicators to test CPI shelter lags.
- Compare `MICH` with SPF, `T10YIE`, or `T5YIFR` expectation proxies.
- Replace `GSCPI` with commodity, import-price, or sectoral supply-shock
  controls.
- Re-estimate the NKPC with longer samples, SPF expectations, lagged inflation,
  and alternative supply-shock controls.
