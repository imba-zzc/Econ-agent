# Monetary Policy Playbook

For monetary-policy questions, combine data with policy text. Do not infer the
central bank reaction function from one speech.

## Text Sources

- FOMC statements
- FOMC minutes
- SEP materials
- Monetary Policy Reports
- Chair speeches and press conferences

## Analysis Pattern

1. Identify the policy question: inflation risk, labor-market risk, growth risk,
   financial stability, reaction function, or transmission.
2. Retrieve relevant policy text over a bounded date range with
   `search_fed_communications` and `retrieve_fed_document` when available.
3. Compare language over time.
4. Tie text changes to observable data.
5. Compare language shifts with market-implied expectations when the question is
   about expectation management.
6. Separate official committee language from individual speaker views.

## Policy-Rule Diagnostics

- Use Taylor-rule-style calculations only as assumption-driven diagnostics.
- State the inflation measure, inflation target, neutral real rate, slack proxy,
  and response coefficients.
- For policy inertia, add a forward-looking rule with expected inflation and an
  interest-rate smoothing term. Report the smoothing parameter and compare it
  with the static rule.
- For neutral-rate uncertainty, add a time-varying r-star proxy such as
  HLWREALRT and report both the rule gap and the ex-ante real-rate gap relative
  to r-star.
- Do not treat a rule-implied rate as the Fed's true reaction function or as an
  optimal-policy recommendation.

## Communication and Market Expectations

- Use `hawkish_dovish_index` to produce a dated communication index.
- Use `communication_market_expectations_gap` to compare that index with DGS2,
  fed funds futures, OIS, or another market-implied policy-rate proxy.
- Interpret DGS2 meeting-to-meeting changes as a broad expectations proxy, not a
  high-frequency surprise. For causal communication effects, require narrow
  event windows around announcements.

## Transmission Designs

- Use local projections or VAR/SVAR designs when the question is about how a
  policy shock affects output, inflation, unemployment, or financial conditions.
- State the estimand, horizon, outcome, shock definition, controls, and sample.
- Raw policy-rate changes are generally endogenous. For causal claims, prefer
  high-frequency monetary surprises, narrative shocks, external instruments, or
  residualized policy shocks.
- Distinguish channels: RANK-style intertemporal substitution, credit-spread
  financial accelerator, and bank-lending or household-liquidity constraints.
- Report diagnostics: aligned dates, sample size, coefficient path, model fit,
  robust standard errors, and sensitivity to controls or horizons.

## Common Caveats

- FOMC statements are consensus documents.
- Speeches may reflect individual views.
- Minutes describe the meeting with a lag.
- Market pricing is not the same as the policy path.
- A policy-rule gap is not a causal transmission estimate.
- A local-projection coefficient is not causal without credible shock
  identification.
