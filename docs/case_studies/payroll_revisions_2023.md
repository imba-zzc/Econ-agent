# Case Study: Payroll Revisions and Real-Time Labor Analysis

## Research Brief

Evaluate whether payroll revisions changed the interpretation of the 2023 U.S.
labor-market cooling narrative.

## Agent Decision

- Workflow: real-time data revision audit
- Topic: data revisions
- Required series: `PAYEMS`
- Required tools: `get_vintage_series`, `make_line_chart`
- Required caveats: vintage data, latest data

## Method

The workflow compares latest PAYEMS with historical vintages. It frames the
research question around the real-time information set: what forecasters and
policymakers could observe at the time, not only what the final revised history
later showed.

The report first compares level paths, then interprets revision direction,
timing, and magnitude. A production extension would also compare monthly changes
and three-month average payroll gains by vintage.

## Outputs

- Report: [`examples/payroll_revisions_2023/memos/payroll_revisions_2023.md`](../../examples/payroll_revisions_2023/memos/payroll_revisions_2023.md)
- Chart: [`examples/payroll_revisions_2023/charts/payroll_revisions.svg`](../../examples/payroll_revisions_2023/charts/payroll_revisions.svg)
- Data manifest: [`examples/payroll_revisions_2023/artifacts/data_manifest.json`](../../examples/payroll_revisions_2023/artifacts/data_manifest.json)
- Tool trace: [`examples/payroll_revisions_2023/artifacts/tool_trace.json`](../../examples/payroll_revisions_2023/artifacts/tool_trace.json)

## What This Demonstrates

- The agent can distinguish latest-data analysis from vintage-data analysis.
- The tool trace records revision-sensitive data retrieval.
- The report explains how data revisions can change macro narratives.
- The method avoids backtesting a real-time claim on revised data only.

## Extensions

- Add labor-force participation, unemployment, household employment, and
  aggregate hours.
- Separate monthly revisions from benchmark revisions.
- Add an event-study view around major payroll revision releases.

