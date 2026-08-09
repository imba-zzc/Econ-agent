# Frontier Macro Research Methods

This document summarizes the frontier macro methods now recorded in the Macro AI
Lab method registry. The project does not claim to fully estimate every method;
instead, it uses the registry to help the agent select an appropriate research
design, state identification requirements, and avoid overstating conclusions.

## Empirical Dynamics and Forecasting

| Method | Use Case | Project Status |
| --- | --- | --- |
| Dynamic factor nowcasting | Real-time activity tracking with many noisy indicators. | Implemented through `dynamic_factor_nowcast`: standardized indicators, PCA-style loadings, scalar Kalman filtering, and ragged-edge handling. |
| GDP-GDI statistical discrepancy | Compare expenditure-side GDP and income-side GDI in real time. | Implemented through `gdp_gdi_discrepancy`; release-vintage tracking is an upgrade path. |
| MIDAS / mixed-frequency forecasting | Monthly, weekly, or daily indicators mapped to quarterly outcomes. | Implemented through `umidas_bridge_estimate` with unrestricted OLS, Ridge/Lasso shrinkage, and restricted Almon polynomial lag weights. |
| FAVAR | Monetary transmission or forecasting with large information sets. | Scaffold method in registry; PCA extraction is an upgrade path. |
| Large Bayesian VAR | High-dimensional forecasting and structural analysis with shrinkage. | Scaffold method in registry; shrinkage prior estimation is an upgrade path. |
| TVP-SVAR with stochastic volatility | Regime changes, evolving shock transmission, changing volatility. | Implemented as rolling VAR(1) coefficient paths with residual-volatility proxies; full Bayesian state-space/Gibbs estimation remains an upgrade path. |

## Identification and Transmission

| Method | Use Case | Project Status |
| --- | --- | --- |
| Local projections | Horizon-specific response coefficients. | Implemented as a compact monetary-transmission case with HAC diagnostics and approximate pointwise confidence bands. |
| RANK/HANK channel diagnostic | Separate intertemporal-substitution, financial-accelerator, and liquidity-constrained household channels. | Implemented as a credit-spread and bank-lending diagnostic; full structural HANK remains an upgrade path. |
| Financial conditions leading signal | Track whether credit and market stress tightens before real-side deterioration. | Implemented through `financial_conditions_leading_signal` using FCI level, change, and z-score diagnostics. |
| High-frequency identification | Monetary-policy surprises around announcement windows. | Implemented in the offline LP-IV workflow through an illustrative high-frequency surprise instrument with weak-IV diagnostics and joint IRF bands; production requires validated event-window surprises. |
| LP-IV / external-instrument local projections | Causal response paths when policy moves are endogenous but external instruments are available. | Implemented through `local_projection_iv_irf` and `run_iv_2sls` with first-stage diagnostics, Anderson-Rubin weak-IV inference, and moving-block-bootstrap joint confidence bands. |
| Proxy SVAR / external instruments | Causal shock identification when valid instruments exist. | Proxy SVAR remains a scaffold; external-instrument LP is implemented. |
| Time-varying proxy-VAR reliability | Tests whether external instruments remain reliable across regimes. | Reference method. |
| Synthetic control | Aggregate policy evaluation with a treated unit and donor pool. | Scaffold method in registry. |
| Panel fixed effects with clustered SEs | Cross-country, cross-state, or regional macro panels. | Implemented through `run_panel_fe_ols` with entity/time effects and one-way clustering. |
| Time-varying r-star policy rule | Assess monetary restrictiveness when the neutral real rate moves. | Implemented through `time_varying_neutral_rate_policy_gap`; alternative r-star models and vintages remain an upgrade path. |

## Structural and Heterogeneous-Agent Macro

| Method | Use Case | Project Status |
| --- | --- | --- |
| New Keynesian Phillips Curve | Inflation persistence, slack, expectations, cost-push shocks. | Reduced-form proxy decomposition implemented; structural NKPC estimation remains an upgrade path. |
| Estimated reduced-form NKPC | Estimate beta, kappa, and theta from aligned inflation, expectation, slack, and supply-pressure data. | Implemented through `estimate_nkpc_parameters` with OLS/HAC diagnostics. |
| HANK channels | Monetary and fiscal transmission with heterogeneous balance sheets and MPCs. | Channel diagnostic implemented; full heterogeneous-agent solver remains a reference path. |
| Sequence-space Jacobian | Solving and estimating heterogeneous-agent models with aggregate shocks. | Computational upgrade path. |
| Structural New Keynesian DSGE solver | Calibrated output-gap, inflation, and policy-rate IRFs under a three-equation NK model. | Implemented as a lightweight NK fixed-point IRF solver with an optional SciPy generalized-Schur/QZ Blanchard-Kahn root-count diagnostic. |
| DSGE / FRB-US references | Structural forecasting and policy counterfactuals. | Reference method for full-scale estimated structural systems. |
| Agent-based macro | Networks, bounded rationality, endogenous fluctuations, financial fragility. | Reference method. |

## Text, ML, and Distributional Macro

| Method | Use Case | Project Status |
| --- | --- | --- |
| Central-bank text embeddings | Policy communication beyond dictionary counts. | Implemented through FinBERT-style sentiment and adjacent-meeting textual surprise with deterministic fallbacks; textual surprise can feed LP-IV as a communication shock instrument. |
| Communication-market expectations gap | Compare official hawkish/dovish language with market-implied policy expectations. | Implemented through `communication_market_expectations_gap`; high-frequency futures surprises remain the causal upgrade. |
| Dynamic topic models | Evolving policy communication themes. | Reference method. |
| Machine-learning macro forecasting | Nonlinear forecasting with many predictors. | Scaffold method requiring out-of-sample validation. |
| Causal ML | Heterogeneous policy effects after identification is supplied. | Scaffold method in registry. |
| Distributional National Accounts | Connecting aggregate national income to quantiles or household groups. | Reference method. |
| Climate macro-financial scenarios | Transition-risk and physical-risk pathways. | Scenario-analysis reference. |

## How The Agent Should Use This Registry

1. Select the method family based on the research question.
2. State whether the method is implemented, scaffolded, or only a reference.
3. Define the estimand before interpretation.
4. State identification assumptions and whether they are satisfied.
5. Report diagnostics: sample, controls, fit, coefficient path, placebo checks,
   donor weights, forecast validation, or scenario assumptions.
6. Avoid claiming causal, structural, or forecast authority unless the required
   design is actually implemented.
