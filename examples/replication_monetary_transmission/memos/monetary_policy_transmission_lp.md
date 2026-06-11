# Monetary Policy Transmission: LP, LP-IV, and Structural NK Research Design

## Executive Summary
This report turns a monetary-policy transmission question into an explicit
multi-layer research design. The workflow constructs a policy-rate shock proxy
from changes in the effective federal funds rate, adds an illustrative
high-frequency monetary-policy surprise as an external instrument, maps real GDP
into annualized quarterly growth, aligns controls, and estimates both OLS local
projections and LP-IV response coefficients. It also adds a calibrated
three-equation New Keynesian structural model and a rolling TVP-SVAR-SV proxy so
the empirical results can be compared with theory and with possible
regime-dependence.

## Bottom Line
The local-projection workflow estimates horizon-specific coefficients linking a
policy-rate change at time t to future real activity. The LP-IV layer uses the
high-frequency surprise to instrument the endogenous policy-rate change, so the
report can explicitly separate a diagnostic association from a more credible
external-instrument estimand. The structural NK layer shows what a standard
calibrated model predicts after a monetary-policy shock, while the TVP-SVAR
diagnostic warns whether a fixed-parameter interpretation is too strong.

## Research Question and Scope
Research brief supplied to the workflow:

> Research objective: Replication-grade monetary transmission scaffold.
>
> Scope and sample: Use a fixed U.S. sample window from 2021-01-01 to 2025-12-31.
> Use FEDFUNDS, MPHFISURP, GDPC1, UNRATE, BAA10Y, and TOTLL. Treat MPHFISURP as
> an illustrative high-frequency policy-surprise series unless a validated live
> event-window source is supplied.
>
> Method execution details:
> 1. Convert real GDP to annualized quarter-over-quarter growth.
> 2. Define the policy shock proxy as the quarterly change in the effective
>    federal funds rate.
> 3. Align outcomes, shock, instrument, and controls on common quarterly dates.
> 4. Estimate local projections with HAC inference and report horizon-specific
>    coefficient paths.
> 5. Estimate LP-IV using the illustrative policy-surprise instrument and report
>    first-stage relevance.
> 6. Add DSGE and TVP-SVAR diagnostics only as model-based or rolling diagnostic
>    benchmarks, not as separate causal identification.
>
> Robustness requirements: record sample size, HAC lag choices, stationarity-test
> status, shock-identification caveats, small-sample caveats, and upgrade path to
> validated futures/OIS/SOFR event-window surprises.

## Data Used
Download date: 2026-06-11.

- FEDFUNDS: Effective Federal Funds Rate; Percent; Monthly; Not Seasonally Adjusted; source=offline_sample
- MPHFISURP: Illustrative High-Frequency Monetary Policy Surprise; Percentage points; FOMC event window aggregated to quarter; Not Seasonally Adjusted; source=offline_sample
- GDPC1: Real Gross Domestic Product; Billions of Chained 2017 Dollars; Quarterly; Seasonally Adjusted Annual Rate; source=offline_sample
- UNRATE: Unemployment Rate; Percent; Monthly; Seasonally Adjusted; source=offline_sample
- BAA10Y: Moody's Seasoned Baa Corporate Bond Yield Relative to 10-Year Treasury; Percent; Monthly; Not Seasonally Adjusted; source=offline_sample
- TOTLL: Loans and Leases in Bank Credit, All Commercial Banks; Billions of U.S. Dollars; Monthly; Seasonally Adjusted; source=offline_sample

Transformations applied:

- Real GDP is converted to annualized quarter-over-quarter growth.
- The policy-rate shock proxy is the quarterly change in FEDFUNDS.
- MPHFISURP is an illustrative high-frequency monetary-policy surprise used as
  an external instrument for LP-IV. In production, replace it with validated fed
  funds futures, OIS, SOFR, or Treasury announcement-window surprises.
- FOMC statement text is converted into an adjacent-meeting textual surprise
  series and aligned as a second, communication-based IV candidate.
- UNRATE and lagged real GDP growth enter as controls in the proof-of-concept
  specification.
- BAA10Y and TOTLL enter as channel diagnostics for financial-accelerator and
  credit/liquidity-constraint mechanisms.

## Indicator Readings
- Latest annualized real GDP growth input: 2.47 on 2025-04-01.
- Latest policy-rate change input: -0.18 on 2025-04-01.
- Latest high-frequency surprise instrument input: -0.05 on 2025-04-01.
- Latest credit spread input: 2.12 on 2025-04-01.
- Latest bank lending input: 12650.00 on 2025-04-01.
- Aligned local-projection sample dates: 2023-04-01, 2023-07-01, 2023-10-01, 2024-01-01, 2024-04-01, 2024-07-01, 2024-10-01, 2025-01-01, 2025-04-01.

## Research Design
The empirical object is a sequence of horizon-specific response coefficients.
For each horizon h, the workflow estimates:

`y_{t+h} = alpha_h + beta_h shock_t + gamma_h controls_t + epsilon_{t+h}`

where `y_{t+h}` is future annualized real GDP growth, `shock_t` is the
quarterly change in the federal funds rate, and controls include lagged output
growth and the unemployment rate. The coefficient `beta_h` is the local
projection estimand for the response of future activity to the policy-rate shock
proxy at horizon h.

The LP-IV layer treats `shock_t` as endogenous and uses a high-frequency
monetary-policy surprise `Z_t` as an external instrument:

First stage:

`shock_t = pi_0 + pi_1 Z_t + pi_2 controls_t + v_t`

Second stage:

`y_{t+h} = alpha_h + beta_h^IV fitted_shock_t + gamma_h controls_t + epsilon_{t+h}`

The first-stage F-statistic, weak instrument flag, Anderson-Rubin p-value, and
grid-inverted Anderson-Rubin confidence set are reported as relevance and weak
IV diagnostics. The exclusion restriction is that the event-window surprise
affects future real activity only through the monetary-policy shock, conditional
on the controls and timing.

The same LP-IV chain is run with an FOMC textual surprise instrument. The
textual surprise is the cosine distance between adjacent policy statements, so
it measures communication novelty rather than the level of hawkish language.
This closes the text-to-IV loop while keeping the causal caveat explicit.

The structural layer solves the calibrated three-equation New Keynesian system:

`x_t = E_t x_{t+1} - (1/sigma)(i_t - E_t pi_{t+1} - r^n_t)`

`pi_t = beta E_t pi_{t+1} + kappa x_t + u_t`

`i_t = rho_i i_{t-1} + (1-rho_i)(phi_pi pi_t + phi_x x_t) + eps_t`

This produces a theory-consistent IRF for the output gap, inflation, and the
policy rate after a contractionary policy shock.

## Method / Model Used
- Local projections in the spirit of Jorda (2005): estimate a separate
  regression for each horizon instead of imposing a full VAR transition matrix.
- Shock proxy: quarterly change in FEDFUNDS. This is transparent but not
  externally identified.
- LP-IV / high-frequency identification: use the illustrative MPHFISURP series
  as `Z_t` to instrument the policy-rate change, then report horizon-specific
  IV response coefficients, first-stage relevance, Anderson-Rubin weak-IV
  inference, and moving-block-bootstrap joint confidence bands.
- Text-as-instrument chain: compute adjacent-meeting FOMC textual surprise from
  policy documents and feed it into `local_projection_iv_irf` as an alternate
  communication shock instrument.
- Structural NK-DSGE solver: solve a calibrated IS curve, NKPC, and smoothed
  Taylor rule with a fixed-point IRF solver, plus a SciPy generalized Schur/QZ
  Blanchard-Kahn root-count diagnostic when NumPy/SciPy are available.
- TVP-SVAR-SV diagnostic: estimate rolling VAR(1) coefficient paths and
  residual-volatility proxies to flag regime dependence. This is not a full
  Bayesian Gibbs sampler, but it gives a runnable time-varying-parameter check.
- Controls: lagged annualized real GDP growth and unemployment rate.
- Channel diagnostics: BAA10Y and TOTLL are used to distinguish a RANK-style
  intertemporal substitution story from HANK-style redistribution,
  balance-sheet, financial-accelerator, and liquidity channels.
- Estimator: small-sample OLS via the MCP `run_ols` tool after the
  `local_projection_design` tool builds horizon-specific design matrices.
- Stationarity diagnostic: run an optional statsmodels Augmented Dickey-Fuller
  check on the transformed outcome and shock series when the econometrics extra
  is available. This is a guardrail against spurious level-on-level regressions.
- Model boundary: without high-frequency surprises, narrative shocks, Romer and
  Romer-style residuals, or external instruments, the coefficient path is a
  policy-rate-change association rather than a structural monetary-policy IRF.

## Method Execution Details
1. Retrieve FEDFUNDS, GDPC1, and UNRATE from the selected provider.
2. Convert GDPC1 levels to annualized quarter-over-quarter growth:
   `400 * log(GDP_t / GDP_(t-1))` is the production target; this lightweight
   implementation uses the equivalent compound-growth approximation.
3. Define the shock proxy as `FEDFUNDS_t - FEDFUNDS_(t-1)`.
4. Align the outcome, shock, high-frequency surprise instrument, lagged
   output-growth control, and unemployment control on the same quarterly dates.
5. Run `run_stationarity_test` on the transformed outcome and shock series.
   If statsmodels is unavailable, record the missing optional engine rather than
   silently treating level regressions as safe.
6. Run `transmission_channel_diagnostics` on BAA10Y and TOTLL so the report can
   discuss credit-spread and bank-lending channels rather than only output
   responses.
7. Solve the calibrated structural NK model with beta, sigma, kappa, Taylor-rule
   coefficients, policy inertia, and a 25 bp policy shock; record the
   determinacy proxy and the output-gap/inflation/rate IRF.
8. Estimate the rolling TVP-SVAR-SV proxy on policy-rate changes, real GDP
   growth, and credit spreads. The workflow records how the lagged policy
   coefficient in the real-growth equation and residual volatility move across
   rolling windows.
9. For h = 1, 2, and 3, call `local_projection_design` to build
   horizon-specific `X_h` and `y_h`.
10. Estimate each horizon regression with `run_ols` using Newey-West/HAC
   covariance; record beta, HAC standard error, approximate 95 percent
   confidence interval, sample size, degrees of freedom, lag length,
   Durbin-Watson residual autocorrelation diagnostic, and R-squared in the
   manifest and tool trace.
11. Estimate each horizon with `local_projection_iv_irf`: first fit the
   policy-rate change on the high-frequency surprise and controls, then use the
   fitted policy shock in the horizon regression; record beta_IV, HAC standard
   error, interval, first-stage F, weak instrument flag, Anderson-Rubin
   diagnostic, and Durbin-Watson.
12. Re-estimate the same LP-IV path using FOMC textual surprise as the
   communication-based instrument, so the NLP sentiment/surprise layer feeds an
   empirical IV estimand instead of stopping at descriptive word counts.
13. Use moving block bootstrap resampling to compute a sup-norm joint
   confidence band for the LP-IV path across horizons.
14. Plot the coefficient on the policy-rate shock across horizons together with
   the approximate HAC 95 percent band as a compact
   impulse-response-style diagnostic, and add the LP-IV coefficient path for
   comparison.

## Identification and Inference
The proof-of-concept design is intentionally conservative about identification.
A true monetary-policy transmission study needs a shock that is orthogonal to
expected macro conditions. A raw change in FEDFUNDS is likely endogenous because
the central bank changes rates in response to inflation, labor-market pressure,
and growth news. Therefore:

- The estimand is a local-projection coefficient conditional on controls, not a
  structural causal effect.
- The LP-IV estimand is closer to a causal response only if the high-frequency
  surprise is relevant for the policy-rate change, exogenous to other macro
  shocks, and affects the outcome only through the policy shock. The first-stage
  F-statistic is a relevance check, not proof of exogeneity.
- The structural NK-DSGE IRF is model-based rather than sample-identified. It is
  informative because it imposes intertemporal substitution, a Phillips curve,
  and a smoothed Taylor rule, but it inherits the calibration and determinacy
  assumptions.
- The TVP-SVAR-SV diagnostic is a rolling-parameter warning system. It does not
  identify structural shocks by itself, but it shows whether coefficient and
  volatility paths are stable enough for a fixed-parameter LP or VAR narrative.
- RANK interpretation emphasizes intertemporal substitution through real rates;
  HANK interpretation requires checking income redistribution, balance sheets,
  credit spreads, and liquidity constraints.
- Credible causal interpretation would require high-frequency policy surprises,
  narrative monetary-policy shocks, external instruments, or residualized policy
  shocks from an estimated reaction function.
- The compact demo reports Newey-West/HAC standard errors with the HAC lag set
  to the response horizon. Production inference should still consider
  alternative lag choices, small-sample corrections, and bootstrap or joint
  confidence bands because local-projection residuals can be serially
  correlated across horizons.
- The LP-IV path also reports moving-block-bootstrap joint confidence bands.
  These bands are evaluated jointly across horizons rather than as isolated
  pointwise intervals.
- If the first-stage F-statistic is below 10, the report treats weak instrument
  risk as binding and foregrounds Anderson-Rubin inference before interpreting
  the IV coefficient path.
- Durbin-Watson is reported as a residual autocorrelation diagnostic. HAC
  corrects inference under serial correlation, but the diagnostic is still
  useful for deciding whether classical OLS is likely to be efficient.
- ADF stationarity diagnostics are reported on transformed variables to reduce
  spurious-regression risk. Failure to reject a unit root should trigger
  differencing, growth-rate transforms, or a cointegration design before
  interpreting OLS associations.
- The small sample is useful for agent demonstration but not sufficient for
  publishable inference.

## Model Output and Diagnostics
Estimated OLS local-projection coefficient path:

- h=1: beta=0.261, HAC se=0.779, HAC CI95=[-1.267, 1.789], n=8, df=4, lag=1, DW=2.316, R2=0.482
- h=2: beta=-0.124, HAC se=0.215, HAC CI95=[-0.546, 0.297], n=7, df=3, lag=2, DW=2.910, R2=0.111
- h=3: beta=1.345, HAC se=0.338, HAC CI95=[0.683, 2.007], n=6, df=2, lag=3, DW=3.122, R2=0.800

Estimated LP-IV coefficient path using the high-frequency surprise instrument:

- h=1: beta_IV=0.707, HAC se=1.081, HAC CI95=[-1.411, 2.825], first-stage F=18.064, weak_IV=False, AR p=0.613, n=8, lag=1, DW=2.420
- h=2: beta_IV=-0.222, HAC se=0.249, HAC CI95=[-0.710, 0.267], first-stage F=15.580, weak_IV=False, AR p=0.731, n=7, lag=2, DW=2.839
- h=3: beta_IV=1.566, HAC se=0.127, HAC CI95=[1.317, 1.815], first-stage F=18.727, weak_IV=False, AR p=0.043, n=6, lag=3, DW=2.815

Moving-block-bootstrap joint confidence bands for the high-frequency LP-IV path:

- h=1: beta_IV=0.707, joint95=[-11.679, 13.093], marginal_bootstrap95=[-1.328, 12.348]
- h=2: beta_IV=-0.222, joint95=[-12.608, 12.164], marginal_bootstrap95=[-4.926, 6.985]
- h=3: beta_IV=1.566, joint95=[-10.820, 13.952], marginal_bootstrap95=[-10.090, 12.283]

Textual-surprise LP-IV coefficient path:

- h=1: beta_textual_IV=11.349, HAC se=2.889, first-stage F=0.157, weak_IV=True, AR p=0.012
- h=2: beta_textual_IV=0.050, HAC se=1.822, first-stage F=0.237, weak_IV=True, AR p=0.982
- h=3: beta_textual_IV=1.218, HAC se=0.451, first-stage F=5.736, weak_IV=True, AR p=0.326

Structural NK-DSGE calibrated IRF, first five horizons:

- h=0: output_gap=-0.417, inflation=-0.083, nominal_rate=0.167
- h=1: output_gap=-0.209, inflation=-0.041, nominal_rate=0.084
- h=2: output_gap=-0.105, inflation=-0.021, nominal_rate=0.042
- h=3: output_gap=-0.052, inflation=-0.010, nominal_rate=0.021
- h=4: output_gap=-0.026, inflation=-0.005, nominal_rate=0.010

Structural NK-DSGE generalized Schur / QZ diagnostics:

- root 1: modulus=1.393, classification=unstable
- root 2: modulus=0.843, classification=stable
- root 3: modulus=1000000000000.000, classification=infinite_unstable

Rolling TVP-SVAR-SV proxy diagnostics:

- 2024-07-01: lagged policy-rate-change coefficient in real-growth equation=5.870; residual volatility=0.089
- 2024-10-01: lagged policy-rate-change coefficient in real-growth equation=-2.687; residual volatility=0.329
- 2025-01-01: lagged policy-rate-change coefficient in real-growth equation=0.686; residual volatility=0.312
- 2025-04-01: lagged policy-rate-change coefficient in real-growth equation=1.716; residual volatility=0.080

Stationarity diagnostics:

- annualized_real_gdp_growth: ADF=-5.397, p=0.000, used_lag=1, conclusion=reject_unit_root_at_5_percent
- policy_rate_change: ADF=-1.311, p=0.624, used_lag=1, conclusion=fail_to_reject_unit_root_at_5_percent
- high_frequency_policy_surprise: ADF=-1.889, p=0.337, used_lag=1, conclusion=fail_to_reject_unit_root_at_5_percent
- fomc_textual_surprise: ADF=-1.013, p=0.748, used_lag=1, conclusion=fail_to_reject_unit_root_at_5_percent

Transmission-channel diagnostics:

{
  "model_family": "rank_hank_channel_diagnostic",
  "rank_channel": {
    "label": "intertemporal substitution channel",
    "proxy": "policy-rate shock and real-rate movement",
    "interpretation": "RANK emphasizes substitution through the real interest rate."
  },
  "hank_channels": {
    "income_redistribution": {
      "proxy": "unemployment and household cash-flow exposure",
      "latest_unemployment": 4.3
    },
    "financial_accelerator": {
      "proxy": "Baa corporate spread over 10-year Treasury",
      "latest_credit_spread": 2.12,
      "credit_spread_z": 0.5907361090190467,
      "signal": true
    },
    "liquidity_constraint": {
      "proxy": "bank loan growth",
      "latest_lending_growth_yoy": 2.761982128350926,
      "signal": false
    }
  },
  "interpretation": "If credit spreads rise or lending growth weakens around tightening, the report should discuss HANK-style redistribution, balance-sheet, and liquidity channels in addition to the RANK intertemporal channel."
}

Statistical consistency checks:

{
  "serial_autocorrelation_warnings": [
    {
      "horizon": 2,
      "durbin_watson": 2.9101068276339115
    },
    {
      "horizon": 3,
      "durbin_watson": 3.1221680999151062
    }
  ],
  "multicollinearity_warnings": [],
  "weak_instrument_warnings": [],
  "requires_serial_autocorrelation_discussion": true,
  "requires_multicollinearity_discussion": false,
  "requires_weak_iv_discussion": false
}

Interpretation: a negative OLS or IV beta at a horizon would be consistent with
tighter policy being associated with weaker future real activity at that
horizon. A positive OLS beta would warn that the raw shock proxy may be
contaminated by policy reaction to strong activity or omitted variables. If the
LP-IV coefficient differs sharply from OLS, the report should interpret that as
evidence that endogeneity of raw policy-rate changes is empirically important,
subject to the instrument's validity.

The pointwise OLS confidence band is intentionally labeled as approximate. It
uses a Newey-West/HAC covariance estimator, while the LP-IV path now also
reports a moving-block-bootstrap joint band across horizons. The weak instrument
diagnostic and Anderson-Rubin output are required reading before attaching a
causal interpretation to the IV coefficient path.

## Evidence
1. The tool trace records planning, data retrieval, local-projection matrix
   construction, stationarity diagnostics, OLS estimation, and chart generation.
2. The manifest stores the exact series metadata, aligned sample, controls, and
   horizon-specific coefficients.
3. MPHFISURP supplies an explicit external-instrument slot, demonstrating how
   high-frequency monetary surprises enter LP-IV rather than being left as a
   verbal caveat.
4. The FOMC textual-surprise series supplies a second external-instrument
   candidate, linking NLP communication measurement directly to the LP-IV
   transmission estimand.
5. The structural NK-DSGE IRF gives a theory-implied benchmark for output-gap,
   inflation, and policy-rate dynamics after a calibrated monetary shock.
6. The QZ diagnostic records generalized eigenvalues and a
   Blanchard-Kahn-style root-count check for the compact NK system.
7. The TVP-SVAR-SV proxy records whether policy-transmission coefficients and
   residual volatility appear regime-dependent in rolling windows.
8. BAA10Y and TOTLL add concrete financial and household-balance-sheet channel
   proxies, which makes the RANK-versus-HANK discussion less abstract.
9. The chart exposes whether the estimated coefficient path is stable across
   horizons and whether the approximate interval is wide enough to make the
   response economically ambiguous.
10. The report explicitly separates association, forecasting, structural model
   implication, and causal
   transmission.

## Charts
- `examples\replication_monetary_transmission\charts\monetary_policy_transmission_lp.svg`: coefficient on the policy-rate shock proxy by horizon with
  approximate Newey-West/HAC 95 percent bands.

## Interpretation
This case demonstrates how a Macro Research Agent can move from a high-level
question to a defensible empirical design. It is deeper than a dashboard because
it defines an estimand, builds horizon-specific regressions, records controls,
and states why identification is incomplete. The result is a research scaffold
that can be upgraded with externally identified shocks and robust inference.

## Robustness Checks
- Replace raw FEDFUNDS changes with high-frequency monetary-policy surprises
  around FOMC announcements.
- Replace the illustrative MPHFISURP instrument with validated narrow-window fed
  funds futures, OIS, SOFR, or Treasury surprise data and verify announcement
  timing.
- Compare the compact NK-DSGE IRF against alternative sigma, kappa, phi_pi,
  phi_x, and policy-inertia calibrations.
- Replace the rolling TVP-SVAR proxy with a full Bayesian TVP-SVAR-SV Gibbs or
  state-space estimator and report convergence diagnostics.
- Add inflation, financial conditions, credit spreads, and commodity-price
  controls.
- Add household balance-sheet, debt-service, and MPC-by-income proxies for a
  richer HANK interpretation.
- Compare local projections with a small VAR estimated on the same variables.
- Estimate on vintage data and enforce release-calendar timing.
- Test alternative HAC lag lengths and add block-bootstrap confidence intervals.
- Test alternative horizons, sample windows, and lag lengths.

## Caveats
- Shock identification is the binding limitation.
- Small sample estimates are unstable and should not be over-interpreted.
- Omitted variables can reverse the sign of the policy coefficient.
- FEDFUNDS may be constrained by policy regimes, effective lower bound periods,
  and changes in operating framework.

## Next Steps
1. Replace the illustrative high-frequency surprise with a validated
   announcement-window shock database.
2. Expand the moving-block-bootstrap settings, compare block lengths, and add
   wild bootstrap variants for small samples.
3. Replace the compact QZ diagnostic with a full Klein/gensys state-space
   solution for richer structural models.
4. Add a Bayesian TVP-SVAR-SV backend and compare regime-specific IRFs.
5. Extend the report to inflation and unemployment responses, not only output.

## Sources
- FRED-compatible series IDs: FEDFUNDS, GDPC1, UNRATE.
- Offline illustrative instrument: MPHFISURP.
- Offline illustrative FOMC policy documents for textual-surprise IV wiring.
- Channel proxy series IDs: BAA10Y, TOTLL.
- Method reference: local projections in the spirit of Jorda (2005).
- Method reference: external instruments / high-frequency identification for
  monetary policy shocks.
- Method reference: three-equation New Keynesian DSGE policy model with
  Blanchard-Kahn-style determinacy logic.
- Research question: Research objective: Replication-grade monetary transmission scaffold.

Scope and sample: Use a fixed U.S. sample window from 2021-01-01 to 2025-12-31.
Use FEDFUNDS, MPHFISURP, GDPC1, UNRATE, BAA10Y, and TOTLL. Treat MPHFISURP as
an illustrative high-frequency policy-surprise series unless a validated live
event-window source is supplied.

Method execution details:
1. Convert real GDP to annualized quarter-over-quarter growth.
2. Define the policy shock proxy as the quarterly change in the effective
   federal funds rate.
3. Align outcomes, shock, instrument, and controls on common quarterly dates.
4. Estimate local projections with HAC inference and report horizon-specific
   coefficient paths.
5. Estimate LP-IV using the illustrative policy-surprise instrument and report
   first-stage relevance.
6. Add DSGE and TVP-SVAR diagnostics only as model-based or rolling diagnostic
   benchmarks, not as separate causal identification.

Robustness requirements: record sample size, HAC lag choices, stationarity-test
status, shock-identification caveats, small-sample caveats, and upgrade path to
validated futures/OIS/SOFR event-window surprises.

