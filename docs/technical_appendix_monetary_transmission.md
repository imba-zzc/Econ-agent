# Technical Appendix: Monetary Transmission Local Projection

This appendix documents the research-grade interpretation of the monetary
transmission case. The implemented workflow is a compact empirical scaffold,
not a publishable causal design by itself.

## Research Object

The target object is a horizon-specific response coefficient:

```text
beta_h = response of future real activity at horizon h to a policy shock at t
```

The implemented equation is:

```text
y_{t+h} = alpha_h + beta_h shock_t + gamma_h controls_t + epsilon_{t+h}
```

The upgraded external-instrument layer is:

```text
shock_t = pi_0 + pi_1 Z_t + pi_2 controls_t + v_t
y_{t+h} = alpha_h + beta_h^IV fitted_shock_t + gamma_h controls_t + epsilon_{t+h}
```

where `Z_t` is a high-frequency monetary-policy surprise.

Current variables:

- `y_{t+h}`: annualized real GDP growth at future horizon h
- `shock_t`: quarterly change in the effective federal funds rate
- `Z_t`: `MPHFISURP`, an illustrative high-frequency monetary-policy surprise
  used as an LP-IV instrument in the offline workflow
- `controls_t`: lagged output growth and unemployment
- `BAA10Y`: credit-spread pressure used as a financial-accelerator proxy
- `TOTLL`: bank-lending growth used as a credit/liquidity-channel proxy

## What Is Implemented

The workflow currently:

1. Loads `FEDFUNDS`, `MPHFISURP`, `GDPC1`, `UNRATE`, `BAA10Y`, and `TOTLL`.
2. Converts real GDP levels into annualized quarterly growth.
3. Constructs a transparent policy-rate change proxy.
4. Aligns outcome, shock, high-frequency instrument, lagged growth, and
   unemployment controls.
5. Runs ADF stationarity diagnostics on the transformed outcome, shock, and
   instrument when
   the optional statsmodels engine is available.
6. Runs channel diagnostics with credit spreads and bank lending so the memo can
   distinguish RANK-style intertemporal substitution from HANK-style
   redistribution, balance-sheet, and liquidity channels.
7. Solves a lightweight structural New Keynesian DSGE benchmark with a
   calibrated IS curve, NKPC, smoothed Taylor rule, and monetary-policy shock.
8. Estimates a rolling TVP-SVAR-SV proxy to track time-varying lag coefficients
   and residual-volatility paths.
9. Builds local-projection design matrices for horizons 1, 2, and 3.
10. Estimates OLS models with coefficients, Newey-West/HAC standard errors,
   Durbin-Watson residual diagnostics, degrees of freedom, HAC lag length,
   R-squared, residuals, and approximate 95 percent intervals.
11. Estimates LP-IV models using `MPHFISURP` as the external instrument and
   reports first-stage relevance diagnostics.
12. Saves a report, chart, data manifest, and tool trace.

## Identification Boundary

The current shock proxy is not exogenous. A change in the policy rate reflects
central-bank reaction to inflation, labor-market conditions, financial stress,
and growth news. Therefore, the current coefficient path is an association
conditional on controls, not a structural monetary-policy impulse response.
The LP-IV layer is causal only if the high-frequency surprise is relevant,
exogenous, and excluded from the outcome equation except through the policy
shock. The structural NK-DSGE IRF is model-based and depends on calibration and
determinacy assumptions. The TVP-SVAR-SV proxy flags time variation, but it does
not identify structural shocks by itself.

## Research-Grade Upgrade Path

### 1. Shock Identification

Replace raw `FEDFUNDS` changes with one of:

- High-frequency FOMC announcement surprises
- Narrative monetary-policy shocks
- External instruments for proxy SVAR or external-instrument local projections
- Residualized shocks from an estimated monetary-policy reaction function

Required diagnostics:

- Shock construction window
- Event-date alignment
- First-stage relevance if using instruments
- Evidence that shocks are not predictable from pre-announcement macro news
- Exclusion-restriction discussion for LP-IV designs

### 2. Inference

The implemented baseline uses Newey-West/HAC standard errors. Research-grade
inference should extend that baseline with:

- HAC lag-length sensitivity
- Block bootstrap bands
- Wild bootstrap bands
- Joint confidence bands across horizons

Required diagnostics:

- Horizon-specific sample size
- Degrees of freedom
- Serial-correlation checks
- Durbin-Watson residual autocorrelation diagnostics
- Unit-root and stationarity checks before level-on-level regressions
- Sensitivity to lag length and controls

### 3. Outcome Expansion

Estimate responses for:

- Real GDP growth
- Industrial production
- Inflation
- Unemployment
- Credit spreads
- Housing starts
- Equity or financial conditions indexes

### 4. Transmission Channels

The implemented channel diagnostic is intentionally lighter than a structural
HANK model. A research-grade extension would add:

- household balance-sheet or debt-service measures
- Survey of Consumer Finances or Consumer Expenditure Survey moments
- SLOOS credit-tightening measures
- income-exposure and marginal-propensity-to-consume heterogeneity
- sequence-space HANK model comparison after a valid monetary-policy shock is
  supplied

### 5. Benchmark Models

Compare local projections with:

- LP-IV using validated high-frequency surprises
- Small VAR
- Proxy SVAR
- FAVAR
- Large Bayesian VAR
- Rolling TVP-SVAR-SV and full Bayesian TVP-SVAR-SV
- Structural New Keynesian DSGE benchmark and larger DSGE systems
- HANK interpretation for heterogeneous household channels

## How This Appendix Supports the Project

The appendix clarifies that the project is not only a memo generator. It exposes
the empirical object, the estimation path, the identification boundary, and the
next technical steps required to move from an agent demo to a research-grade
macroeconomic workflow.
