# High-Frequency Monetary Policy Shock LP-IV Design

## Research Task

Upgrade the monetary-transmission local-projection case from a transparent
policy-rate-change proxy to a high-frequency monetary-policy shock design with
an external-instrument LP-IV estimator.

## Research Motivation

Raw changes in the policy rate are endogenous because the central bank reacts to
expected inflation, labor-market conditions, financial stress, and growth news.
High-frequency identification uses asset-price movements in narrow windows
around policy announcements to isolate policy surprises that are less likely to
be contaminated by slow-moving macro fundamentals.

## Implemented Workflow

1. Build an FOMC announcement calendar.
2. Retrieve or construct high-frequency asset-price surprises around each
   announcement window.
3. Classify the surprise:
   - target-rate surprise
   - path or forward-guidance surprise
   - information-effect component if available
4. Align announcement shocks with monthly or quarterly macro outcomes.
5. Estimate external-instrument local projections with the LP-IV workflow.
6. Report first-stage relevance, sample alignment, event-window definition, and
   robustness to alternative shock decompositions.

## Method Registry Links

Relevant registry methods:

- `high_frequency_identification`
- `local_projection_iv`
- `proxy_svar`
- `local_projections`
- `time_varying_proxy_var_reliability`

## Required Data

- FOMC announcement dates and times
- Federal funds futures, OIS, Treasury yields, or other high-frequency asset
  prices around the announcement window
- Macro outcomes such as industrial production, real GDP growth, inflation,
  unemployment, credit spreads, and financial conditions

## Identification Requirements

The design needs:

- A narrow event window
- Evidence that the shock is not predictable from pre-announcement information
- A distinction between pure monetary shocks and central-bank information effects
- Robustness to alternative event-window lengths
- External-instrument relevance diagnostics if used in proxy SVAR or
  external-instrument local projections

## How It Extends the Demo

The `monetary_policy_transmission_lp` case now defines the local-projection
estimand, builds horizon-specific design matrices, estimates OLS and LP-IV
responses, and reports approximate intervals. The offline demo includes
`MPHFISURP`, an illustrative high-frequency policy surprise series, so the
project can demonstrate the external-instrument logic without requiring a live
tick-data feed.

## Implementation Status

Status: implemented for the offline LP-IV demonstration.

The production boundary is explicit: the bundled `MPHFISURP` series is an
illustrative sample instrument. A publication-grade run should replace it with a
validated FOMC event-window surprise series, document the event window, and
report first-stage relevance and exogeneity diagnostics.
