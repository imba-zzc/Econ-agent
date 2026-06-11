# Monetary Transmission Local Projection

## Research Task

Design a local-projection study of U.S. monetary-policy transmission from
policy-rate shocks to real activity.

## Agent Planning Decision

- Case ID: `monetary_policy_transmission_lp`
- Topic: `monetary_policy_transmission`
- Required series: `FEDFUNDS`, `MPHFISURP`, `GDPC1`, `UNRATE`, `BAA10Y`, `TOTLL`
- Required tools: `local_projection_design`, `local_projection_iv_irf`,
  `structural_nk_dsge_solver`, `tvp_svar_stochastic_volatility_diagnostic`,
  `run_stationarity_test`, `run_ols`, `transmission_channel_diagnostics`,
  `make_line_chart`
- Required caveats: shock identification and small-sample inference

## Method

The workflow estimates horizon-specific local-projection coefficients:

```text
y_(t+h) = alpha_h + beta_h shock_t + gamma_h controls_t + epsilon_(t+h)
```

The compact demo uses annualized real GDP growth as the outcome, the quarterly
change in the effective federal funds rate as a transparent shock proxy, and
lagged output growth plus unemployment as controls.

The upgraded workflow also estimates an LP-IV version. It uses `MPHFISURP`, an
illustrative high-frequency monetary-policy surprise, as an external instrument
for the policy-rate change and reports first-stage relevance. For production
research, this placeholder should be replaced with validated fed funds futures,
OIS, SOFR, or Treasury announcement-window surprises.

The current output reports Newey-West/HAC standard errors, Durbin-Watson
residual diagnostics, ADF stationarity checks when statsmodels is available,
degrees of freedom, HAC lag length, R-squared, and approximate 95 percent
intervals for the policy-shock coefficient at each horizon. The confidence
bands are useful for demonstrating the workflow's inferential plumbing, but
they are not a substitute for lag-sensitivity analysis, bootstrap or joint
bands, or dedicated IV covariance in publication-scale inference.

The workflow adds a structural benchmark through `structural_nk_dsge_solver`.
It solves a calibrated three-equation New Keynesian model and reports the
output-gap, inflation, and policy-rate impulse responses to a contractionary
monetary shock. It also adds `tvp_svar_stochastic_volatility_diagnostic`, a
rolling VAR coefficient and residual-volatility proxy that flags whether fixed
parameter assumptions are plausible.

The upgraded workflow adds a channel diagnostic. `BAA10Y` summarizes
credit-spread pressure for a financial-accelerator channel, while `TOTLL`
summarizes bank-lending growth as a proxy for liquidity-constrained or
hand-to-mouth household transmission. This lets the memo distinguish a
RANK-style intertemporal-substitution story from HANK-style redistribution and
balance-sheet channels without claiming to solve a full HANK model.

## Identification

The design deliberately separates a reproducible empirical scaffold from causal
interpretation. Raw policy-rate changes are likely endogenous because monetary
policy responds to inflation, labor-market conditions, and growth news. A
credible causal transmission design would replace the proxy with high-frequency
monetary-policy surprises, narrative shocks, external instruments, or residuals
from a policy reaction function.

The LP-IV result is causal only under relevance, exogeneity, and exclusion
restrictions. The structural NK result is a calibrated model implication, not a
sample-identified causal estimate. The TVP diagnostic is a regime-dependence
check, not a structural shock identification scheme.

## Outputs

- Report: `examples/monetary_policy_transmission_lp/memos/monetary_policy_transmission_lp.md`
- Chart: `examples/monetary_policy_transmission_lp/charts/monetary_policy_transmission_lp.svg`
- Manifest: `examples/monetary_policy_transmission_lp/artifacts/data_manifest.json`
- Tool trace: `examples/monetary_policy_transmission_lp/artifacts/tool_trace.json`
- Technical appendix: `docs/technical_appendix_monetary_transmission.md`

## Why This Case Is Useful

This case demonstrates that the agent can move beyond descriptive dashboards. It
defines an estimand, constructs horizon-specific design matrices, records
controls and aligned dates, estimates a coefficient path, and states the
identification assumptions needed for causal interpretation. The channel
diagnostics make the economic interpretation richer while preserving the
boundary between implemented diagnostics and full structural modeling.
