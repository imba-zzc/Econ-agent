# Case Study: Policy Rule Gap

## Research Brief

Compare the actual federal funds rate with a Taylor-rule-style policy diagnostic
and assess the sensitivity of the policy gap.

## Agent Decision

- Workflow: policy-rule diagnostic
- Topic: monetary policy rule
- Required series: `FEDFUNDS`, `CPILFESL`, `T10YIE`, `UNRATE`, `HLWREALRT`
- Required tools: `policy_gap`, `forward_looking_policy_gap`,
  `time_varying_neutral_rate_policy_gap`, `make_line_chart`
- Required caveats: rule is a diagnostic, neutral rate uncertainty

## Method

The workflow computes a Taylor-rule-style benchmark from inflation, labor-market
slack, a neutral real-rate assumption, and an inflation target. It also computes
a forward-looking smoothed version that uses market-implied expected inflation
and an interest-rate smoothing term. The upgraded workflow also replaces the
fixed neutral-rate assumption with a time-varying r-star proxy, `HLWREALRT`,
and reports the ex-ante real-rate gap versus r-star. The policy gap is defined
as the actual federal funds rate minus the rule-implied rate.

The report treats the rule as a disciplined benchmark for policy discussion, not
as a policy recommendation and not as the Federal Reserve's true reaction
function.

## Outputs

- Report: [`examples/monetary_policy_rule_gap/memos/monetary_policy_rule_gap.md`](../../examples/monetary_policy_rule_gap/memos/monetary_policy_rule_gap.md)
- Chart: [`examples/monetary_policy_rule_gap/charts/monetary_policy_rule_gap.svg`](../../examples/monetary_policy_rule_gap/charts/monetary_policy_rule_gap.svg)
- Data manifest: [`examples/monetary_policy_rule_gap/artifacts/data_manifest.json`](../../examples/monetary_policy_rule_gap/artifacts/data_manifest.json)
- Tool trace: [`examples/monetary_policy_rule_gap/artifacts/tool_trace.json`](../../examples/monetary_policy_rule_gap/artifacts/tool_trace.json)

## What This Demonstrates

- The agent can select a policy diagnostic rather than a data-only summary.
- The report states assumptions explicitly.
- The chart shows the gap between actual, static diagnostic, forward-looking
  smoothed, and time-varying r-star-adjusted rates.
- The limitations section guards against treating a rule as a policy prescription.

## Extensions

- Add core PCE inflation.
- Compare unemployment gaps, output gaps, and employment gaps.
- Compare expectation proxies such as `T10YIE`, `T5YIFR`, `MICH`, or SPF.
- Compare `HLWREALRT` with alternative r-star estimates, vintages, and
  uncertainty bands.
- Report a grid of smoothing parameters, especially values around 0.8 to 0.9.
