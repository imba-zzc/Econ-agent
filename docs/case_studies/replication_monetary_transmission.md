# Replication-Grade Monetary Transmission Scaffold

This case turns the local-projection monetary-transmission workflow into a
fixed-window replication scaffold. It is still a scaffold because the bundled
`MPHFISURP` series is illustrative; publication-grade use requires a validated
announcement-window surprise series.

## One-Command Run

```powershell
python scripts\run_replication_case.py --case monetary_transmission
```

The command writes:

- Main memo, chart, data manifest, and tool trace
- `tables/series_manifest.csv`
- `memos/robustness_monetary_transmission.md`

## Research Contract

- Fixed baseline window: 2021-01-01 to 2025-12-31
- Case: `monetary_policy_transmission_lp`
- Baseline series: `FEDFUNDS`, `MPHFISURP`, `GDPC1`, `UNRATE`, `BAA10Y`, `TOTLL`
- Baseline estimand: horizon-specific response of annualized real GDP growth to
  a policy-rate shock proxy
- Causal status: diagnostic unless the shock proxy is replaced by a validated
  external instrument

## Publication-Grade Upgrade Path

1. Replace the illustrative policy-surprise series with futures, OIS, SOFR, or
   Treasury event-window surprises tied to an announcement calendar.
2. Add release-vintage data where the policy information set matters.
3. Run lag-length, HAC-window, sample-window, and control-set sensitivity.
4. Add bootstrap or joint confidence bands across horizons.
5. Compare OLS local projections, LP-IV, and a small VAR on the same sample.
