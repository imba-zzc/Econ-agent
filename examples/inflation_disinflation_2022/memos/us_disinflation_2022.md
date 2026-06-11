# U.S. Disinflation Since 2022: Goods First, Shelter Later

## Executive Summary
This memo decomposes the U.S. disinflation narrative into three channels:
core goods, shelter, and labor-market pressure. The workflow first retrieves CPI
component indexes and labor-market context series, then transforms the price
indexes into year-over-year inflation rates. The resulting evidence is most
consistent with an early goods-led disinflation followed by a slower shelter
adjustment. Labor-market indicators provide context for services inflation, but
the workflow does not claim causal identification.

## Bottom Line
U.S. disinflation since 2022 is best read as goods-led at first, with shelter
inflation adjusting more slowly. Labor-market cooling is consistent with lower
services pressure, but this workflow treats that evidence as suggestive rather
than causal identification.

## Research Question and Scope
Research brief supplied to the workflow:

> What drove U.S. disinflation since 2022: goods, shelter, or labor-market cooling?

## Data Used
Download date: 2026-06-11. Data mode: offline sample observations.

- CPIAUCSL: Consumer Price Index for All Urban Consumers: All Items; Index 1982-1984=100; Monthly; Seasonally Adjusted; source=offline_sample
- CPILFESL: Consumer Price Index for All Urban Consumers: All Items Less Food and Energy; Index 1982-1984=100; Monthly; Seasonally Adjusted; source=offline_sample
- CUSR0000SAH1: Consumer Price Index for All Urban Consumers: Shelter; Index 1982-1984=100; Monthly; Seasonally Adjusted; source=offline_sample
- CUSR0000SACL1E: Consumer Price Index for All Urban Consumers: Commodities Less Food and Energy; Index 1982-1984=100; Monthly; Seasonally Adjusted; source=offline_sample
- UNRATE: Unemployment Rate; Percent; Monthly; Seasonally Adjusted; source=offline_sample
- CES0500000003: Average Hourly Earnings of All Employees, Total Private; Dollars per Hour; Monthly; Seasonally Adjusted; source=offline_sample
- MICH: University of Michigan: Inflation Expectation; Percent; Monthly; Not Seasonally Adjusted; source=offline_sample
- GSCPI: Global Supply Chain Pressure Index; Standard deviations from average value; Monthly; Not Seasonally Adjusted; source=offline_sample

Transformations applied:

- Year-over-year percent change for CPI component indexes.
- Reduced-form NKPC proxy decomposition using MICH expected inflation, UNRATE
  slack, and GSCPI supply-chain pressure.
- Latest data can differ from vintage data; use the payroll revisions case for a
  dedicated real-time data example.

## Indicator Readings
Latest transformed readings in this run:

- Core CPI year-over-year inflation: 3.57 on 2025-01-01.
- Shelter CPI year-over-year inflation: 4.43 on 2025-01-01.
- Core goods CPI year-over-year inflation: -0.41 on 2025-01-01.
- MICH expected inflation input: 3.10 on 2025-01-01.
- GSCPI supply pressure input: -0.10 on 2025-01-01.
- NKPC proxy pressure: 1.7346052622538108;
  components={
  "expectations": 2.015,
  "marginal_cost": -0.02499999999999991,
  "supply_shock": -0.2553947377461894
}.
- Estimated reduced-form NKPC parameters: beta=1.052, kappa=1.985, theta=0.291, covariance=hac_newey_west, DW=3.245.
- Labor-market context:
- UNRATE: latest observed value is 4.30 on 2025-06-01.
- CES0500000003: latest observed value is 36.00 on 2025-01-01.

## Research Design
The workflow treats CPI component indexes as accounting evidence. It asks which
components moved first and which components remained sticky. The labor-market
series are deliberately used as contextual indicators rather than as a structural
Phillips-curve estimate. This distinction matters because a component can
contribute mechanically to disinflation without proving the causal mechanism
behind the movement.

## Method / Model Used
- Inflation decomposition: CPI component indexes are transformed into
  year-over-year inflation rates and compared by timing, persistence, and relative
  contribution.
- Phillips-curve context: unemployment and wage growth are used as macro context
  for services pressure, not as an identified structural Phillips curve.
- NKPC proxy decomposition: expected inflation, marginal-cost slack, and supply
  pressure proxies are reported separately so the memo can distinguish anchored
  expectations from supply-side normalization.
- Estimated NKPC layer: the same aligned inputs are passed into the local OLS
  engine as `pi_t = beta E_t[pi_(t+1)] + kappa mc_t + theta supply_t + u_t`.
  The reported coefficient estimates use Newey-West/HAC inference and a
  Durbin-Watson residual diagnostic; they are reduced-form sample estimates,
  not calibrated constants.
- Timing diagnostic: the component chart separates early goods disinflation from
  lagged shelter adjustment.
- Identification stance: this report is descriptive and accounting-based unless a
  later extension adds an exogenous shock, instrument, or formal structural model.

## Method Execution Details
1. Load headline CPI, core CPI, shelter CPI, core-goods CPI, unemployment, and
   average hourly earnings.
2. Transform CPI component indexes into year-over-year inflation rates using the
   same-calendar-period previous-year value.
3. Compare component timing: identify which series decelerates first, which
   remains persistent, and which component explains the slowest part of core CPI.
4. Compute a reduced-form NKPC proxy:
   `pi_t = beta E_t[pi_(t+1)] + kappa mc_t + theta SupplyShock_t + residual_t`.
   MICH proxies expectations, the unemployment gap proxies marginal cost, and
   GSCPI proxies supply pressure.
5. Estimate the aligned reduced-form NKPC with the local `run_ols` engine. The
   dependent variable is core CPI year-over-year inflation; regressors are MICH
   expected inflation, the unemployment-gap marginal-cost proxy, and standardized
   GSCPI. The estimate records beta, kappa, theta, HAC standard errors,
   confidence intervals, R-squared, and Durbin-Watson in the manifest.
6. Use unemployment and wage growth only as Phillips-curve context. The workflow
   does not estimate a structural Phillips curve or claim an exogenous labor
   demand shock.
7. Report the component chart as an accounting decomposition, then list what
   additional data would be required for causal identification.

## Estimand, Identification, and Diagnostics
- Estimand: component-level inflation rates and reduced-form NKPC coefficients
  beta, kappa, and theta over the aligned sample; neither is a structural causal
  parameter without stronger restrictions.
- Identification: descriptive accounting. Causal claims would require an
  exogenous supply shock, labor-market shock, or identified Phillips-curve
  specification.
- Diagnostics: compare component persistence, turning points, and divergence
  between shelter and non-shelter core inflation; inspect whether expected
  inflation remains anchored while GSCPI normalizes.
- Failure mode: if year-over-year rates hide turning points, use monthly
  annualized inflation and market-rent indicators.

## Evidence
1. Core goods inflation cools earlier than shelter in the component chart,
   consistent with supply normalization and relative-price adjustment.
2. Shelter inflation remains a lagged and sticky component, which can delay the
   decline in core inflation even after goods inflation has normalized.
3. UNRATE and CES0500000003 provide labor-market context, but this run does not
   identify a structural Phillips curve or an exogenous labor-demand shock.
4. MICH and GSCPI discipline the macro interpretation: disinflation is more
   convincing when supply pressure fades without an unanchoring of long-run
   inflation expectations.
5. The estimated NKPC layer reports whether the sample points toward anchored
   expectations, a flat Phillips curve, or supply-driven disinflation. A small
   kappa is interpreted as a flat reduced-form Phillips-curve signal, not as
   proof that slack is irrelevant structurally.
6. The chart should be read as a timing and contribution diagnostic: it helps
   identify which pieces of inflation moved, not why they moved in a causal
   sense.

## Charts
- `examples\inflation_disinflation_2022\charts\inflation_components.svg`: CPI component year-over-year inflation rates.

## Interpretation
The accounting evidence points to goods disinflation as an early driver of the
inflation decline. Shelter follows with a lag, so the timing of rent pass-through
matters for core inflation. Labor-market cooling is relevant for services
inflation, but the memo separates consistency from causality.

## Robustness Checks
- Compare CPI results with PCE inflation, especially core PCE services excluding
  housing, before making claims about the Federal Reserve's preferred inflation
  gauge.
- Use market-rent indicators to check whether CPI shelter is lagging current
  rental-market conditions.
- Compare MICH with SPF or market-implied inflation compensation such as T10YIE
  and T5YIFR.
- Replace GSCPI with commodity-price or import-price shocks as alternative
  supply-side proxies.
- Estimate the NKPC with SPF or market-implied expectations, lagged inflation,
  longer samples, and alternative HAC lag choices.
- Re-run the analysis with monthly annualized inflation to identify turning
  points that may be hidden in year-over-year rates.
- Use vintage data if the question is about what policymakers knew at a specific
  historical date.

## Caveats
- CPI shelter lags market rents.
- Latest-data analysis can differ from vintage-data analysis.
- Correlation between labor-market cooling and disinflation is not causality.
- Offline mode uses a compact sample dataset; use `--live` with `FRED_API_KEY`
  for live retrieval.

## Next Steps
1. Add PCE component data from BEA for a Fed-preferred inflation comparison.
2. Add market-rent indicators to separate shelter lags from current rent
   pressure.
3. Estimate a small services-inflation regression with wage growth, unemployment,
   and lagged inflation as controls, clearly labeling it as correlational.

## Sources
- FRED/ALFRED-compatible series IDs: CPIAUCSL, CPILFESL, CUSR0000SAH1,
  CUSR0000SACL1E, UNRATE, CES0500000003, MICH, GSCPI.
- Research question: What drove U.S. disinflation since 2022: goods, shelter, or labor-market cooling?
