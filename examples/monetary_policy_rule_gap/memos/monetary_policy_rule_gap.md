# Monetary Policy Rule Gap

## Executive Summary
This memo compares the actual federal funds rate with a Taylor-rule-style
diagnostic. The goal is not to prescribe policy, but to make the policy-rate
discussion disciplined: inflation, slack assumptions, the inflation target, and
the neutral real rate are made explicit.

## Bottom Line
The Taylor-rule-style diagnostic compares the actual fed funds rate with a simple
inflation-and-slack rule. In this sample, the actual rate is 4.15
and the backward-looking rule-implied rate is 4.76, leaving a
policy gap of -0.61 percentage points. The forward-looking smoothed
rule uses T10YIE expected inflation and policy inertia with rho=0.85; its
smoothed gap is 0.04 percentage points. Replacing
the constant neutral-rate assumption with the HLWREALRT r-star proxy gives a
time-varying r-star gap of -0.08
percentage points and an ex-ante real-rate gap versus r-star of
0.56 percentage
points.

## Research Question and Scope
Research brief supplied to the workflow:

> How does the fed funds rate compare with a Taylor-rule-style policy diagnostic?

## Data Used
Download date: 2026-06-11.

- FEDFUNDS: Effective Federal Funds Rate; Percent; Monthly; Not Seasonally Adjusted; source=offline_sample
- CPILFESL: Consumer Price Index for All Urban Consumers: All Items Less Food and Energy; Index 1982-1984=100; Monthly; Seasonally Adjusted; source=offline_sample
- T10YIE: 10-Year Breakeven Inflation Rate; Percent; Monthly; Not Seasonally Adjusted; source=offline_sample
- UNRATE: Unemployment Rate; Percent; Monthly; Seasonally Adjusted; source=offline_sample
- HLWREALRT: Holston-Laubach-Williams Real-Time Estimate of the Natural Real Rate; Percent; Quarterly; Not Seasonally Adjusted; source=offline_sample

Transformations applied:

- Inflation/slack policy-rule diagnostic using core CPI inflation and
  unemployment as a slack proxy.
- Forward-looking Taylor-rule diagnostic using T10YIE expected inflation and
  interest-rate smoothing.
- Time-varying neutral-rate diagnostic using HLWREALRT as the r-star proxy.

## Rule Inputs and Assumptions
- Actual policy rate input: FEDFUNDS.
- Inflation input: CPILFESL transformed into a latest inflation reading.
- Forward-looking inflation input: T10YIE.
- Slack proxy: UNRATE relative to an assumed natural unemployment rate.
- Interest-rate smoothing: `i_t = rho i_(t-1) + (1-rho) i_target`, with
  rho=0.85.
- Inflation target: 2.0 percent.
- Neutral real rate assumption: 0.5 percent.
- Time-varying r-star input: HLWREALRT latest value
  1.30 percent.
- Diagnostic output: actual rate minus rule-implied rate = -0.61
  percentage points.
- Forward-looking smoothed diagnostic output: actual rate minus smoothed
  rule-implied rate = 0.04 percentage points.
- Time-varying r-star diagnostic output: actual rate minus r-star-smoothed
  rule-implied rate = -0.08 percentage
  points.

## Research Design
The workflow uses a policy rule as a benchmark, not as a structural description
of the Federal Reserve reaction function. The diagnostic is useful because it
forces the memo to state assumptions. It is limited because different choices for
the neutral rate, inflation measure, and slack proxy can materially change the
rule-implied rate.

## Method / Model Used
- Taylor-rule-style diagnostic: compare the actual fed funds rate with a
  rule-implied rate based on inflation, target inflation, slack, and a neutral
  real-rate assumption.
- Baseline form: policy rate equals neutral real rate plus inflation plus
  responses to the inflation gap and labor-market slack.
- Forward-looking form: replace realized inflation with market-implied expected
  inflation and smooth the target rate toward last period's policy rate.
- Time-varying r-star form: replace the constant neutral real-rate assumption
  with a dated r-star proxy so the policy gap changes when the structural
  neutral-rate benchmark moves.
- Slack proxy: unemployment is used as a simple slack proxy; production versions
  should compare unemployment gaps, output gaps, and employment gaps.
- Sensitivity analysis: the rule-implied rate is sensitive to the neutral rate,
  inflation measure, target, and slack coefficient, so it should be treated as a
  diagnostic band rather than a prescription.

## Method Execution Details
1. Use FEDFUNDS as the actual policy-rate series.
2. Transform core CPI into an inflation input and compare it with the 2 percent
   inflation target.
3. Use unemployment relative to an assumed natural rate as the baseline slack
   proxy.
4. Compute the rule-implied rate as neutral real rate plus inflation plus
   responses to the inflation gap and slack gap.
5. Compute a forward-looking target using T10YIE, then apply interest-rate
   smoothing so the implied policy rate adjusts gradually rather than jumping to
   the target.
6. Replace the constant neutral real rate with HLWREALRT and recompute the
   target. This asks whether nominal-rate restrictiveness comes from higher
   expected inflation, labor-market slack, or a higher structural r-star.
7. Compute the ex-ante real-rate gap as `FEDFUNDS - expected inflation - r-star`;
   positive values mean policy is above the neutral real-rate benchmark under
   that expectation proxy.
8. Define the policy gap as actual rate minus rule-implied rate and interpret
   positive and negative signs explicitly.
9. Treat the result as one point in a grid of possible policy-rule
   specifications, not as the Federal Reserve's true reaction function.

## Estimand, Identification, and Diagnostics
- Estimand: policy-rule gap under stated assumptions.
- Identification: normative/diagnostic benchmark. It does not identify the
  central bank reaction function or the optimal policy rate.
- Diagnostics: sensitivity to constant versus time-varying neutral real rate,
  inflation measure, slack proxy, response coefficients, smoothing rho,
  expected-inflation proxy, and real-time data vintages.
- Failure mode: a single rule can be misleading when the natural rate, output
  gap, or inflation expectations are poorly measured.

## Evidence
1. FEDFUNDS gives the actual policy rate.
2. CPILFESL provides an inflation input.
3. T10YIE provides a forward-looking inflation-compensation input.
4. UNRATE proxies labor-market slack.
5. HLWREALRT gives the report a time-varying r-star benchmark, allowing the
   memo to ask whether policy is restrictive relative to a moving neutral-rate
   estimate rather than a fixed 0.5 percent assumption.
6. The chart compares the actual rate with the backward-looking rule,
   forward-looking smoothed rule, and time-varying r-star rule, making policy
   inertia and neutral-rate uncertainty visible.

## Charts
- `examples\monetary_policy_rule_gap\charts\monetary_policy_rule_gap.svg`: actual fed funds rate and rule-style diagnostic.

## Interpretation
The diagnostic is useful for disciplined policy discussion, but it is not a
structural model of the Federal Reserve reaction function.

## Robustness Checks
- Recompute the rule with core PCE inflation.
- Compare T10YIE with T5YIFR, MICH, or SPF inflation expectations.
- Replace unemployment slack with an output gap or employment gap.
- Vary the neutral real rate assumption.
- Compare constant r-star with HLWREALRT, HLW model vintages, and alternative
  neutral-rate estimates.
- Vary the smoothing parameter rho between 0.8 and 0.9.
- Compare multiple policy-rule specifications rather than relying on one rule.

## Caveats
- Rule is a diagnostic, not a policy recommendation.
- Neutral rate uncertainty is material.
- Market-implied inflation compensation includes risk premia and liquidity premia;
  it is not a pure expectation.
- Output-gap and unemployment-gap choices can change the rule-implied rate.
- A production version should compare multiple policy rules and real-time data.

## Next Steps
1. Add a grid of policy-rule specifications.
2. Add real-time inflation and unemployment vintages.
3. Compare rule gaps with FOMC language and market-implied policy paths.
4. Estimate a reaction-function benchmark with lagged policy rates and expected
   inflation vintages.

## Sources
- FRED-compatible series IDs: FEDFUNDS, CPILFESL, T10YIE, UNRATE, HLWREALRT.
- Method reference: Taylor-rule-style monetary policy diagnostic.
- Research question: How does the fed funds rate compare with a Taylor-rule-style policy diagnostic?
