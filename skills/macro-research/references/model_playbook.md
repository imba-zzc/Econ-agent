# Model Playbook

Use models as diagnostics, not as automatic conclusions. Always state the
identification or forecasting limits.

## Nowcasting

- Use nowcast-style composites when the question concerns current-quarter GDP or
  real-time activity.
- Cite dynamic-factor and GDPNow-style nowcasting references when discussing the
  method.
- Use MIDAS or mixed-frequency state-space language when monthly, weekly, or
  daily indicators are mapped into quarterly macro outcomes.
- Compare real GDP with real GDI when a nowcast or real-time activity question
  may hinge on the expenditure-income statistical discrepancy.
- Use FAVAR or large Bayesian VAR references when the question requires a large
  information set rather than a small hand-picked dashboard.
- Caveat: simple weighted indicators are not official forecasts and are not a
  Kalman-filtered dynamic factor model, MIDAS regression, FAVAR, or large BVAR.

## Recession Risk

- Use Sahm-rule-style unemployment deterioration for labor-market recession
  monitoring.
- Combine with activity and financial indicators rather than treating one rule as
  sufficient.
- When available, add a financial-conditions index such as NFCI or ANFCI. Treat
  it as a leading stress indicator and discuss transmission lags from asset
  prices and credit conditions to unemployment and activity.
- Caveat: pandemic distortions and structural breaks can weaken historical
  recession indicators.

## Monetary Policy Diagnostics

- Use Taylor-rule-style diagnostics for disciplined policy-rate comparisons.
- State assumptions about the inflation target, neutral real rate, and slack
  proxy.
- When the brief concerns actual central-bank behavior, include
  forward-looking expectations and interest-rate smoothing rather than relying
  only on a static backward-looking rule.
- When the brief asks whether policy is restrictive, use a time-varying r-star
  proxy instead of only a fixed neutral real-rate assumption. Report the ex-ante
  real-rate gap versus r-star.
- Caveat: a rule is not a policy recommendation and does not identify the
  central bank reaction function.

## Local Projections

- Use local projections for impulse-response style questions.
- Report the horizon-specific equation, shock definition, outcome definition,
  controls, sample alignment, coefficient interpretation, and inference
  assumptions.
- Treat raw policy-rate changes as a transparent shock proxy, not as an
  externally identified monetary-policy shock.
- If a high-frequency monetary-policy surprise is available, use LP-IV to
  instrument the policy-rate move and report the first-stage relevance statistic.
- Upgrade path: high-frequency monetary surprises, narrative shocks, external
  instruments, or residualized shocks from a policy reaction function.
- Caveat: local projections still require credible shock identification and
  robust standard errors.

## Causal Transmission Designs

- For monetary transmission, distinguish policy-rule diagnostics from causal
  impulse responses.
- Use proxy SVAR or local projections with external instruments when the
  research question is causal.
- Use high-frequency identification when policy surprises can be measured around
  announcement windows.
- Separate an illustrative sample surprise from a validated event-window
  surprise database. Do not imply that a placeholder series satisfies
  exogeneity.
- Use time-varying proxy-VAR reliability language when the instrument may work
  differently across policy regimes.
- State the estimand: horizon-specific response coefficient, impulse response,
  or forecast object.
- Report small-sample, weak-instrument, and omitted-variable risks.

## Inflation Structure

- Use New Keynesian Phillips Curve language when discussing inflation
  persistence, slack, expectations, and cost-push shocks.
- Use an NKPC proxy decomposition when the workflow includes inflation
  expectations and a supply-pressure proxy.
- If aligned observations are available, estimate reduced-form NKPC parameters
  with inflation as the outcome and expectations, marginal-cost slack, and
  supply pressure as regressors. Report beta, kappa, theta, covariance type,
  Durbin-Watson, and sample size.
- Do not claim a structural NKPC estimate unless expectations, slack, lagged
  inflation, supply controls, and identification restrictions are actually
  modeled.
- Distinguish component accounting from structural inflation dynamics.

## Heterogeneous-Agent Channels

- Use HANK references when discussing monetary transmission through income
  exposure, balance sheets, marginal propensities to consume, and redistribution.
- Use credit spreads and bank lending as concrete channel proxies when the
  report needs to distinguish RANK-style intertemporal substitution from
  financial-accelerator or hand-to-mouth household mechanisms.
- Use sequence-space Jacobian references when discussing how modern HANK models
  are solved or estimated around aggregate shocks.
- Do not claim a HANK solution unless the model includes household
  heterogeneity, policy functions, and equilibrium aggregation.

## Text, NLP, and Communication

- Use text embeddings, topic models, or supervised classifiers when central-bank
  communication must be measured beyond dictionary counts.
- Preserve source dates, document type, and text window.
- Compare communication scores with market-implied expectations such as
  two-year Treasury yield changes or futures surprises when the question is
  about expectation management. State whether the design is a broad diagnostic
  or a true high-frequency event-window identification.
- Caveat: embeddings and topic scores are measurement models, not the policy
  reaction function.

## Machine Learning and Causal ML

- Use machine-learning macro forecasting references when the task is nonlinear
  prediction with many indicators.
- Require pseudo-out-of-sample validation, benchmark models, leakage checks, and
  interpretability diagnostics.
- Use causal machine learning only after the identification strategy is stated:
  instruments, event timing, synthetic control, panel design, or credible
  quasi-experimental variation.
- Caveat: ML prediction is not causal identification.

## Quasi-Experimental Macro

- Use synthetic control for aggregate policy interventions with a treated unit
  and donor pool.
- Report pre-treatment fit, placebo tests, donor weights, and post-treatment
  sensitivity.
- Do not use synthetic control language without a clear treated unit, donor pool,
  and intervention date.

## Distributional and Micro-Linked Macro

- Use Distributional National Accounts language when linking national income to
  household groups or income quantiles.
- State whether the analysis uses tax, survey, administrative, or national
  accounts data.
- Caveat: distributional macro requires reconciliation assumptions that can
  materially affect conclusions.

## Computational and Scenario Methods

- Use agent-based macro references for endogenous fluctuations, networks,
  bounded rationality, and financial fragility.
- Use climate macro-financial scenario references for transition-risk and
  physical-risk questions.
- Do not claim scenario results are forecasts; they are conditional pathways.

## Structural Models

- Use DSGE and FRB/US references to frame structural policy analysis.
- Use the compact structural NK solver when the task asks for a calibrated
  three-equation New Keynesian benchmark. Report the IS curve, NKPC, Taylor rule,
  calibration, determinacy proxy, and IRF.
- Use the rolling TVP-SVAR-SV diagnostic when the task asks whether monetary
  transmission or volatility changes across regimes.
- Do not claim this project solves full DSGE, FRB/US, or Bayesian TVP-SVAR-SV
  systems unless a dedicated validated solver is connected.
