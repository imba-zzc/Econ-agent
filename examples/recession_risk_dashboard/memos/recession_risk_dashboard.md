# Recession Risk Dashboard

## Executive Summary
This memo summarizes recession risk using a multi-indicator dashboard. It
combines a Sahm-rule-style unemployment deterioration signal, a yield-curve
indicator, and real-activity proxies. The dashboard is designed to support risk
monitoring, not to produce a single binary recession forecast.

## Bottom Line
The recession-risk dashboard combines labor-market deterioration, yield-curve
information, and real-activity indicators. The Sahm-rule-style indicator is
currently below its 0.5 percentage-point signal threshold in this sample,
while the composite activity score is 1.17 when standardized
across the included indicators.

## Research Question and Scope
Research brief supplied to the workflow:

> What do current indicators say about U.S. recession risk?

## Data Used
Download date: 2026-06-11.

- UNRATE: Unemployment Rate; Percent; Monthly; Seasonally Adjusted; source=offline_sample
- T10Y2Y: 10-Year Treasury Constant Maturity Minus 2-Year Treasury Constant Maturity; Percent; Monthly; Not Seasonally Adjusted; source=offline_sample
- INDPRO: Industrial Production: Total Index; Index 2017=100; Monthly; Seasonally Adjusted; source=offline_sample
- HOUST: Housing Starts: Total New Privately Owned Housing Units Started; Thousands of Units; Monthly; Seasonally Adjusted Annual Rate; source=offline_sample
- NFCI: Chicago Fed National Financial Conditions Index; Index; Weekly; Not Seasonally Adjusted; source=offline_sample

Transformations applied:

- Sahm-rule-style unemployment deterioration indicator.
- Nowcast-style composite activity score from standardized indicators.

## Indicator Readings
- Sahm-rule-style value: 0.27; threshold: 0.50; signal: False.
- Latest three-month unemployment average: 4.27.
- Prior 12-month minimum three-month unemployment average: 4.00.
- Composite activity score: 1.17.
- Financial conditions leading stress signal: True;
  NFCI latest=0.18,
  change=0.23,
  z-score=2.11.
- Latest observed inputs:
- UNRATE: latest observed value is 4.30 on 2025-06-01.
- T10Y2Y: latest observed value is 0.34 on 2025-04-01.
- INDPRO: latest observed value is 104.00 on 2025-04-01.
- HOUST: latest observed value is 1365.00 on 2025-04-01.
- NFCI: latest observed value is 0.18 on 2025-04-01.

## Research Design
The workflow uses a dashboard approach because recession risk is not well
captured by one indicator. The Sahm-rule-style measure focuses on labor-market
deterioration; the yield curve captures financial-cycle information; and
industrial production and housing starts proxy real activity. The NFCI adds a
leading financial-conditions layer because credit and asset-pricing stress can
tighten before the real economy deteriorates. The model avoids stating a
recession probability because this implementation is not an estimated
probability model.

## Method / Model Used
- Sahm-rule-style signal: compute unemployment deterioration from the latest
  three-month unemployment average relative to the prior 12-month minimum.
- Financial-cycle signal: use the 10-year minus 2-year Treasury spread as a
  yield-curve indicator.
- Financial-conditions signal: use NFCI as a leading credit and market-stress
  proxy. The tool evaluates the level, recent tightening, and z-score, then
  records whether financial conditions are sending a leading stress signal.
- Activity composite: standardize real-activity indicators into a transparent
  nowcast-style dashboard score.
- Model boundary: this is not a probit, logit, or machine-learning recession
  probability model; it is a monitoring framework.

## Method Execution Details
1. Compute a Sahm-rule-style unemployment deterioration signal from the latest
   three-month unemployment average and the prior 12-month minimum.
2. Use the 10-year minus 2-year Treasury spread as a financial-cycle indicator.
3. Run `financial_conditions_leading_signal` on NFCI. A higher NFCI indicates
   tighter-than-average financial conditions; a positive change flags recent
   tightening that can precede unemployment deterioration.
4. Standardize industrial production, housing starts, and the yield-curve input
   before aggregating them into the activity score.
5. Interpret the dashboard jointly. A recession-risk concern is stronger when
   labor deterioration, financial-cycle stress, tighter financial conditions,
   and weak activity line up.
6. Do not translate the dashboard into a recession probability unless a formal
   probability model is estimated and validated out of sample.

## Estimand, Identification, and Diagnostics
- Estimand: recession-risk monitoring signals, not a structural recession
  probability.
- Identification: predictive monitoring. The design does not identify a causal
  recession shock.
- Diagnostics: signal threshold, component z-scores, NFCI tightening, indicator
  agreement, and sensitivity to pandemic-era observations.
- Failure mode: historical recession rules can fail under structural breaks,
  unusual labor-market dynamics, or policy-driven yield-curve distortions.

## Evidence
1. The Sahm-rule-style indicator summarizes unemployment deterioration relative
   to the prior year.
2. The yield curve spread provides financial-cycle context.
3. Industrial production and housing starts provide real-activity context.
4. The composite score helps summarize whether the included activity indicators
   are jointly running above or below their own sample averages.
5. NFCI gives the dashboard a forward-looking financial stress channel, which
   helps distinguish real-side deterioration from tighter market and credit
   conditions that may feed through with lags.

## Charts
- `examples\recession_risk_dashboard\charts\recession_risk_indicators.svg`: unemployment, yield-curve, and NFCI indicators.

## Interpretation
This is a dashboard, not a recession forecast. It combines indicators that are
useful for monitoring risk, but it does not estimate a full probability model.

## Robustness Checks
- Add initial unemployment claims, real personal income, consumption, credit
  spreads, and alternative FCI measures such as ANFCI or G-FCI.
- Estimate the dashboard on vintage data so that recession-risk signals are not
  contaminated by later revisions.
- Compare the Sahm-rule-style signal with NBER recession dates and real-time
  recession probability models.

## Caveats
- Indicator is not a forecast and should not be interpreted mechanically.
- Pandemic distortions can weaken historical recession rules.
- A production dashboard should add claims, consumption, credit spreads, and
  real-time data revisions.

## Next Steps
1. Add a probabilistic recession model with out-of-sample validation.
2. Add vintage data for all inputs.
3. Add a monitoring view that updates as new monthly releases arrive.

## Sources
- FRED-compatible series IDs: UNRATE, T10Y2Y, INDPRO, HOUST.
- Financial-conditions series ID: NFCI.
- Method reference: Sahm-rule-style indicator and nowcast-style composite score.
- Research question: What do current indicators say about U.S. recession risk?
