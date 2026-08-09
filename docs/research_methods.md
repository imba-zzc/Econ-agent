# Research Methods

This project uses lightweight diagnostics and method references rather than
full-scale structural model estimation.

## Nowcasting

- `dynamic_factor_nowcast` estimates a lightweight one-factor activity signal:
  indicators are standardized, loadings are initialized from the panel, and a
  scalar Kalman filter updates the factor when ragged-edge releases arrive. The
  workflow still stores the weighted z-score composite as an auditable fallback.
- The nowcast workflow also compares real GDP and real GDI growth through
  `gdp_gdi_discrepancy`. GDP and GDI are theoretically equivalent measures of
  aggregate activity, but in real time their statistical discrepancy can carry
  useful signal about whether the expenditure or income side is giving the more
  cautious read.
- `midas_bridge_design` prepares a mixed-frequency bridge design matrix when
  monthly, weekly, or daily indicators must be mapped to quarterly outcomes
  without discarding release-timing information.
- `umidas_bridge_estimate` turns that design into implemented MIDAS estimates:
  unrestricted OLS, Ridge/Lasso shrinkage for long lag windows, or restricted
  Almon polynomial lag weights. Production forecasting should still use rolling
  pseudo-out-of-sample validation.
- FAVAR and large Bayesian VAR methods are recorded for high-dimensional
  forecasting and structural analysis with large macro information sets.
- References:
  - New York Fed Nowcast: https://www.newyorkfed.org/research/policy/nowcast
  - Atlanta Fed GDPNow explainer: https://www.atlantafed.org/research-and-data/data/gdpnow/explainer
  - FRED-MD database: https://www.tandfonline.com/doi/abs/10.1080/07350015.2015.1086655

## Recession Risk

- `sahm_rule_indicator` computes a Sahm-rule-style labor-market deterioration
  indicator.
- `financial_conditions_leading_signal` adds a forward-looking financial-stress
  layer using an index such as NFCI. It reports the latest level, recent change,
  z-score, and whether financial conditions are tightening ahead of real-side
  deterioration.
- Reference:
  - FRED real-time Sahm rule recession indicator: https://fred.stlouisfed.org/series/SAHMREALTIME
  - Chicago Fed NFCI: https://fred.stlouisfed.org/series/NFCI

## Monetary Policy Diagnostics

- `policy_gap` compares the actual policy rate with a Taylor-rule-style
  diagnostic.
- `forward_looking_policy_gap` extends the static Taylor-rule diagnostic with
  inflation expectations and interest-rate smoothing:
  `i_t = rho i_(t-1) + (1-rho) i_t_target`. This reflects policy inertia and
  avoids interpreting every one-period rule deviation as an immediate policy
  mistake.
- `time_varying_neutral_rate_policy_gap` replaces a fixed neutral real-rate
  assumption with a dated r-star proxy such as HLWREALRT. It reports the
  smoothed rule gap and the ex-ante real-rate gap versus r-star, which is the
  relevant restrictiveness diagnostic when the neutral rate is moving.
- Policy-rule diagnostics are kept separate from causal monetary-policy
  transmission. A rule gap is an assumption-driven benchmark, not the Federal
  Reserve reaction function and not an optimal-policy prescription.
- Reference:
  - Taylor rule paper: https://www.bu.edu/econ/files/2011/01/TaylorRule.pdf
  - New York Fed r-star: https://www.newyorkfed.org/research/policy/rstar

## Local Projections

- `local_projection_design` prepares horizon-specific regression matrices for
  impulse-response style analysis.
- The monetary-policy transmission workflow estimates a compact proof-of-concept
  local projection from a policy-rate shock proxy to future real activity.
- `local_projection_iv_irf` upgrades the same horizon-specific design to an
  external-instrument local projection. It instruments the endogenous
  policy-rate change with a high-frequency monetary-policy surprise, reports the
  first-stage relevance statistic, and estimates the second stage with the same
  HAC diagnostics used elsewhere.
- `transmission_channel_diagnostics` adds credit-spread and bank-lending
  proxies so the report can distinguish a representative-agent intertemporal
  substitution channel from financial-accelerator and liquidity-constrained
  household channels.
- The report states the equation, estimand, controls, aligned sample,
  horizon-specific coefficients, Newey-West/HAC standard errors, approximate 95
  percent intervals, HAC lag choice, Durbin-Watson residual autocorrelation
  diagnostics, ADF stationarity checks when statsmodels is available, and why
  raw policy-rate changes are not a fully identified monetary-policy shock.
- Recommended causal upgrade path: replace the illustrative high-frequency
  surprise with validated fed funds futures, OIS, SOFR, or Treasury
  announcement-window surprises; add narrative shocks, proxy SVAR, HAC lag
  sensitivity grids, block bootstrap bands, and joint confidence bands.
- Advanced identification diagnostics now include time-varying proxy-VAR
  reliability checks, which ask whether an external instrument remains valid
  across policy regimes.
- References:
  - Jorda local projections article: https://www.aeaweb.org/articles?id=10.1257/0002828053828518
  - FRBSF local projections working paper: https://www.frbsf.org/research-and-insights/publications/working-papers/2024/08/local-projections/
  - Gertler-Karadi high-frequency instruments: https://www.aeaweb.org/articles?id=10.1257%2Fmac.20130329

## Inflation Structure

- Disinflation workflows use component accounting plus Phillips-curve context.
- `nkpc_pressure_decomposition` implements a reduced-form NKPC proxy using
  expected inflation, unemployment-gap slack, and a supply-pressure proxy. It is
  designed to discipline the narrative around expectations anchoring and
  cost-push normalization.
- `estimate_nkpc_parameters` upgrades the NKPC block from fixed weights to an
  estimated reduced-form equation. It aligns core inflation, expected inflation,
  marginal-cost slack, and supply pressure, then estimates beta, kappa, and theta
  with the same OLS/HAC diagnostics used elsewhere in the project.
- The workflow does not claim a full structural NKPC estimate unless lagged
  inflation, expectations, slack, supply controls, and identification
  restrictions are modeled explicitly.

## HANK and Structural Channels

- HANK-style transmission is included as an interpretation reference for income
  exposure, balance sheets, marginal propensities to consume, and redistribution.
- The implemented channel diagnostic uses credit spreads and bank lending as
  concrete proxies for financial-accelerator and hand-to-mouth household
  constraints, while keeping a full HANK solution out of scope.
- Sequence-space Jacobian methods are recorded as the computational frontier for
  solving and estimating heterogeneous-agent models with aggregate shocks.
- `structural_nk_dsge_solver` implements a lightweight three-equation New
  Keynesian model with an IS curve, NKPC, and smoothed Taylor rule. It solves a
  calibrated saddle-path fixed point, reports a Taylor-principle determinacy
  proxy, and produces output-gap, inflation, and policy-rate IRFs after a
  monetary-policy shock. This is a compact structural benchmark, not a full
  generalized-Schur Klein/gensys implementation.
- Full HANK and large-scale estimated DSGE systems remain out of scope for the
  lightweight demo, but the method registry states what would be required to add
  them.

## Time-Varying Structural Time Series

- `tvp_svar_stochastic_volatility_diagnostic` implements a rolling VAR(1)
  parameter path with equation-level residual-volatility proxies. It is designed
  to flag whether monetary-transmission coefficients and volatility appear
  regime-dependent.
- The diagnostic is not a full Bayesian TVP-SVAR-SV Gibbs sampler. Production
  structural use should add state-space estimation, sign or external-instrument
  restrictions, convergence diagnostics, and regime-specific impulse responses.

## Text, Machine Learning, and Causal ML

- `hawkish_dovish_index` computes a deterministic hawkish/dovish communication
  index and exports a `shock_series` that can be aligned with macro outcomes.
- `communication_market_expectations_gap` compares the communication index with
  market-implied expectations, such as DGS2 changes on FOMC dates. It reports a
  standardized communication-minus-market gap and correlation. This is a broad
  diagnostic unless narrow-window futures or OIS surprises are supplied.
- Central-bank text embeddings and dynamic topic models are recorded as the
  upgrade path from dictionary counts to richer communication measurement. When
  the optional `text-embeddings` extra is installed, the same tool can attempt
  Sentence-BERT-style semantic similarity scoring; FinBERT-style pipelines can
  be connected through the optional `transformers` dependency.
- Machine-learning macro forecasting is recorded for nonlinear, high-dimensional
  prediction, but requires strict pseudo-out-of-sample validation.
- Causal machine learning is recorded for heterogeneous policy-effect designs,
  but only after a credible identification strategy has been supplied.

## Quasi-Experimental and Distributional Macro

- `run_panel_fe_ols` estimates compact two-way fixed-effects panel regressions
  with entity and time effects plus one-way clustered standard errors. This is
  the baseline tool for cross-country, cross-state, or regional macro panels
  where unit heterogeneity and common time shocks must be absorbed.
- Synthetic control is recorded for country, state, or regional macro policy
  interventions with an explicit donor pool.
- Distributional National Accounts are recorded for linking aggregate national
  income to household or quantile-level outcomes.
- These methods are reference designs in the current project; they are not used
  for causal claims unless the report states the treated unit, donor pool,
  identifying assumptions, and validation checks.

## Computational and Scenario Methods

- Agent-based macro models are recorded for endogenous fluctuations, networks,
  bounded rationality, and financial fragility.
- Climate macro-financial scenario analysis is recorded for transition-risk and
  physical-risk scenario workflows, especially NGFS-style scenario comparisons.

## Structural Model References

- The project records DSGE and FRB/US references for future structural-policy
  extensions, but it does not implement a full solver.
- `econometrics_engine_status` reports optional backend availability for
  `statsmodels`, `numpy`, `scipy`, `sentence-transformers`, `transformers`, and
  `juliacall`. This is the integration path for mature econometric engines such
  as statsmodels state-space models, external Bayesian VAR implementations, or a
  Julia/R/Matlab bridge.
- References:
  - New York Fed DSGE model: https://www.newyorkfed.org/research/policy/dsge
  - Federal Reserve model documentation: https://www.federalreserve.gov/econres/us-models-about.htm
