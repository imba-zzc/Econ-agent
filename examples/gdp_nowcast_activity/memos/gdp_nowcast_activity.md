# GDP Nowcast-Style Activity Assessment

## Executive Summary
This memo uses a nowcast-style activity dashboard to summarize current U.S.
growth conditions before relying on a final GDP release alone. It combines real
GDP, real GDI, industrial production, retail sales, housing starts, and an
inverted unemployment signal into a transparent standardized composite.

## Bottom Line
The nowcast-style activity score is 1.06 in this sample. Positive
values indicate that recent activity indicators are running above their own
sample averages, while negative values indicate softer activity. The latest
GDP-GDI growth discrepancy is 1.945300547032014,
which flags whether the production-side and income-side activity signals agree.

## Research Question and Scope
Research brief supplied to the workflow:

> What does a nowcast-style activity dashboard imply for U.S. growth?

## Data Used
Download date: 2026-06-11.

- GDPC1: Real Gross Domestic Product; Billions of Chained 2017 Dollars; Quarterly; Seasonally Adjusted Annual Rate; source=offline_sample
- A261RX1Q020SBEA: Real Gross Domestic Income; Billions of Chained 2017 Dollars; Quarterly; Seasonally Adjusted Annual Rate; source=offline_sample
- INDPRO: Industrial Production: Total Index; Index 2017=100; Monthly; Seasonally Adjusted; source=offline_sample
- RSAFS: Advance Retail Sales; Millions of Dollars; Monthly; Seasonally Adjusted; source=offline_sample
- HOUST: Housing Starts: Total New Privately Owned Housing Units Started; Thousands of Units; Monthly; Seasonally Adjusted Annual Rate; source=offline_sample
- UNRATE: Unemployment Rate; Percent; Monthly; Seasonally Adjusted; source=offline_sample

Transformations applied:

- Standardized latest values for activity indicators.
- Weighted composite inspired by real-time nowcasting practice.
- GDP-GDI growth discrepancy diagnostic using real GDP and real GDI.

## Component Readings
Composite-score components:

{
  "GDPC1": {
    "z_score": 1.5038508064757465,
    "weight": 0.25
  },
  "A261RX1Q020SBEA": {
    "z_score": 1.2657772063998252,
    "weight": 0.2
  },
  "INDPRO": {
    "z_score": 1.7905475715715105,
    "weight": 0.2
  },
  "RSAFS": {
    "z_score": 1.5435542669322768,
    "weight": 0.15
  },
  "HOUST": {
    "z_score": -0.062307747331670944,
    "weight": 0.1
  },
  "UNRATE_inverse": {
    "z_score": -1.5015143870590966,
    "weight": 0.1
  }
}

Latest observed inputs:

- GDPC1: latest observed value is 23880.00 on 2025-04-01.
- A261RX1Q020SBEA: latest observed value is 23115.00 on 2025-04-01.
- INDPRO: latest observed value is 104.00 on 2025-04-01.
- RSAFS: latest observed value is 752000.00 on 2025-04-01.
- HOUST: latest observed value is 1365.00 on 2025-04-01.
- UNRATE: latest observed value is 4.30 on 2025-06-01.

GDP-GDI discrepancy diagnostic:

{
  "model_family": "gdp_gdi_statistical_discrepancy",
  "common_dates": [
    "2023-04-01",
    "2023-07-01",
    "2023-10-01",
    "2024-01-01",
    "2024-04-01",
    "2024-07-01",
    "2024-10-01",
    "2025-01-01",
    "2025-04-01"
  ],
  "rows": [
    {
      "date": "2023-04-01",
      "gdp_growth": 2.693452049382694,
      "gdi_growth": 1.7960934370029324,
      "gdp_minus_gdi": 0.8973586123797617
    },
    {
      "date": "2023-07-01",
      "gdp_growth": 4.306253193882914,
      "gdi_growth": 1.7880648062337023,
      "gdp_minus_gdi": 2.5181883876492117
    },
    {
      "date": "2023-10-01",
      "gdp_growth": 2.4690196382265217,
      "gdi_growth": 1.7801076311152686,
      "gdp_minus_gdi": 0.6889120071112531
    },
    {
      "date": "2024-01-01",
      "gdp_growth": 2.6308615461880347,
      "gdi_growth": 1.6830546363747256,
      "gdp_minus_gdi": 0.9478069098133091
    },
    {
      "date": "2024-04-01",
      "gdp_growth": 2.4378507227105883,
      "gdi_growth": 1.4985964910041893,
      "gdp_minus_gdi": 0.939254231706399
    },
    {
      "date": "2024-07-01",
      "gdp_growth": 2.5978297019652485,
      "gdi_growth": 1.4047194962760745,
      "gdp_minus_gdi": 1.193110205689174
    },
    {
      "date": "2024-10-01",
      "gdp_growth": 2.060902681711574,
      "gdi_growth": 1.0484838336080493,
      "gdp_minus_gdi": 1.0124188481035246
    },
    {
      "date": "2025-01-01",
      "gdp_growth": 2.4814309110113175,
      "gdi_growth": 0.7835418000468053,
      "gdp_minus_gdi": 1.6978891109645122
    },
    {
      "date": "2025-04-01",
      "gdp_growth": 2.4661327794453625,
      "gdi_growth": 0.5208322324133485,
      "gdp_minus_gdi": 1.945300547032014
    }
  ],
  "latest": {
    "date": "2025-04-01",
    "gdp_growth": 2.4661327794453625,
    "gdi_growth": 0.5208322324133485,
    "gdp_minus_gdi": 1.945300547032014
  },
  "average_discrepancy": 1.3155820956054622,
  "interpretation": "GDP and GDI are theoretically equivalent but measured from different sides of the accounts. A wide GDP-GDI gap is a nowcast warning about statistical discrepancy and the difference between production-side and income-side signals."
}

## Research Design
The workflow follows the logic of nowcasting: higher-frequency indicators arrive
before final GDP estimates and can provide an early read on activity. The
workflow also compares GDP with GDI because production-side and income-side
measures are theoretically equivalent but can diverge materially in real time.
This implementation uses a simple weighted composite rather than a full dynamic
factor model. The design is transparent and easy to evaluate, while leaving room
for a more formal model later.

## Method / Model Used
- Nowcast-style composite: standardize recent values of GDP, GDI, industrial
  production, retail sales, housing starts, and unemployment, then combine them
  into an activity score.
- GDP-GDI statistical discrepancy: compare annualized growth in real GDP and
  real GDI to detect whether income-side data tell a weaker or stronger story
  than production-side GDP.
- Bridge-model logic: monthly indicators are used as early signals for quarterly
  growth before final GDP data are fully observed.
- Dynamic-factor reference: the demo uses a transparent weighted composite; a
  production version can replace it with a dynamic factor or mixed-frequency
  state-space model.
- Release-calendar discipline: a full implementation should only use indicators
  already released by the nowcast date.

## Method Execution Details
1. Map each series to an expenditure or activity channel: GDP as production-side
   anchor, GDI as income-side anchor, industrial production as production,
   retail sales as demand, housing starts as residential investment, and
   unemployment as an inverted labor signal.
2. Standardize the indicators before aggregation so units do not dominate the
   composite.
3. Apply transparent weights and record component z-scores in the manifest.
4. Compute the GDP-GDI discrepancy so the report can discuss whether apparent
   growth strength is production-side strength, income-side strength, or a
   measurement split.
5. Interpret the score relative to the sample mean of included indicators, not
   as an official GDP forecast.
6. State where a production model would replace the composite with a
   mixed-frequency dynamic-factor model, bridge equations, and release-calendar
   handling.

## Estimand, Identification, and Diagnostics
- Estimand: current-quarter activity signal from a weighted indicator composite.
- Identification: forecasting design, not causal identification.
- Diagnostics: component contributions, GDP-GDI discrepancy, pseudo
  out-of-sample nowcast errors, missing-release handling, and comparison with
  GDPNow-style benchmarks.
- Failure mode: weights that are transparent but not estimated can be badly
  calibrated if the economy enters a new regime.

## Evidence
1. Real GDP anchors the production-side growth assessment.
2. Real GDI adds an income-side check on whether growth strength is statistically
   broad or concentrated in one side of the accounts.
3. Industrial production, retail sales, and housing starts provide timely
   monthly activity signals.
4. The unemployment-rate component is inverted so that higher unemployment
   lowers the activity score.
5. The composite score records each component's standardized contribution in the
   manifest, which makes the nowcast-style judgment auditable.

## Charts
- `examples\gdp_nowcast_activity\charts\gdp_nowcast_activity.svg`: selected nowcast-style activity inputs including real GDP and
  real GDI.

## Interpretation
This workflow follows the logic of nowcasting: use currently available
high-frequency indicators to summarize the state of activity before final GDP
data are fully observed.

## Robustness Checks
- Re-estimate indicator weights using pseudo out-of-sample forecast performance.
- Add inventory, trade, durable goods, and construction spending indicators.
- Track GDI and average GDP-GDI growth as alternative anchors when statistical
  discrepancy is large.
- Use release-date calendars so the model only uses information available at the
  nowcast date.
- Compare the composite with Atlanta Fed GDPNow and New York Fed Nowcast style
  methodologies.

## Caveats
- Nowcast is not an official forecast.
- Indicator weights are simplified and not estimated by a Kalman filter.
- GDP and GDI are both revised; a wide discrepancy is a warning flag, not a
  definitive answer about true activity.
- A production model should use real-time releases, missing-data handling, and
  density forecasts.

## Next Steps
1. Add a real-time release calendar and missing-data bridge equations.
2. Backtest nowcast errors against realized GDP, realized GDI, and average
   GDP-GDI growth.
3. Add model uncertainty bands or density forecasts.

## Sources
- FRED-compatible series IDs: GDPC1, A261RX1Q020SBEA, INDPRO, RSAFS, HOUST,
  UNRATE.
- Method references: GDPNow-style nowcasting and dynamic factor nowcasting.
- Research question: What does a nowcast-style activity dashboard imply for U.S. growth?
