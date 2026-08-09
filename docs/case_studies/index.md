# Case Studies

These case studies show how Macro AI Lab turns a detailed macro research brief
into reproducible outputs: a report, chart, data manifest, and tool trace.

## Featured Cases

| Case | Research Task | Methods | Artifacts |
| --- | --- | --- | --- |
| [U.S. Disinflation Since 2022](inflation_disinflation_2022.md) | Decompose the U.S. disinflation narrative into goods, shelter, and labor-market channels. | CPI component decomposition, NKPC proxy decomposition, estimated reduced-form NKPC parameters. | `examples/inflation_disinflation_2022` |
| [Payroll Revisions and Real-Time Labor Analysis](payroll_revisions_2023.md) | Test whether payroll revisions changed the 2023 labor-market narrative. | Latest-vs-vintage comparison, revision diagnostics, real-time information-set framing. | `examples/payroll_revisions_2023` |
| [FOMC Language and Market Expectations](fomc_inflation_language.md) | Compare FOMC inflation language with market-implied policy expectations. | Hawkish/dovish index, FinBERT-style sentiment, textual surprise, DGS2 expectation proxy, communication-market gap. | `examples/fomc_inflation_language` |
| [Recession Risk Dashboard](recession_risk_dashboard.md) | Monitor recession risk across labor, financial, and real-side indicators. | Sahm-rule-style signal, yield curve, NFCI leading signal, dynamic-factor activity signal. | `examples/recession_risk_dashboard` |
| [GDP Nowcast-Style Activity Assessment](gdp_nowcast_activity.md) | Assess current U.S. growth conditions with expenditure-side and income-side activity signals. | Dynamic-factor activity signal, z-score fallback, GDP-GDI discrepancy, nowcast caveats. | `examples/gdp_nowcast_activity` |
| [Policy Rule Gap](monetary_policy_rule_gap.md) | Compare the federal funds rate with a forward-looking Taylor-rule-style diagnostic. | Static, smoothed, and time-varying r-star policy-rule gaps. | `examples/monetary_policy_rule_gap` |
| [Monetary Transmission Local Projection](monetary_policy_transmission_lp.md) | Design a local-projection study from policy-rate shocks to real activity. | Horizon-specific estimands, shock identification, RANK/HANK channel diagnostics, model diagnostics. | `examples/monetary_policy_transmission_lp` |
| [High-Frequency Monetary Policy Shock LP-IV Design](high_frequency_monetary_policy_shock_lp_iv.md) | Upgrade monetary-transmission analysis with high-frequency policy surprises. | High-frequency identification, LP-IV, first-stage relevance, proxy SVAR extension. | `examples/monetary_policy_transmission_lp` |
| [Replication-Grade Monetary Transmission Scaffold](replication_monetary_transmission.md) | Run a fixed-window monetary-transmission scaffold with explicit robustness artifacts. | One-command replication run, LP/LP-IV checks, robustness memo, series manifest table. | `examples/replication_monetary_transmission` |

## How To Read A Case

Each case documents:

- the user research brief
- the agent planning decision
- the economic method and how it is applied
- the generated report and chart
- the provenance files that make the run auditable
- caveats and natural extensions

## Technical Extensions

- [Monetary Transmission Technical Appendix](../technical_appendix_monetary_transmission.md)
- [Monetary Transmission Notebook](../../notebooks/monetary_transmission_lp_demo.ipynb)
- [MIDAS Bridge Notebook](../../notebooks/midas_bridge_demo.ipynb)
