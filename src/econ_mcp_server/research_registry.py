from __future__ import annotations

RESEARCH_METHODS = {
    "dynamic_factor_nowcast": {
        "label": "Dynamic factor nowcasting",
        "use_for": "Real-time GDP and activity tracking with many noisy indicators.",
        "implementation": "Implemented through `dynamic_factor_nowcast`, a lightweight one-factor model that standardizes indicator panels, initializes loadings with PCA-style weights, and runs a scalar Kalman filter over ragged-edge releases. `composite_activity_score` keeps a z-score fallback.",
        "sources": [
            "https://www.newyorkfed.org/research/policy/nowcast",
            "https://www.newyorkfed.org/research/staff_reports/sr1152",
        ],
    },
    "gdpnow_style_nowcast": {
        "label": "GDPNow-style expenditure nowcasting",
        "use_for": "Mapping incoming spending, trade, investment, and inventory data to real GDP growth.",
        "implementation": "The project records this as a reference method and uses activity proxies in the example workflow.",
        "sources": [
            "https://www.atlantafed.org/research-and-data/data/gdpnow/explainer",
            "https://www.atlantafed.org/cqer/research/gdpnow",
        ],
    },
    "mixed_frequency_midas": {
        "label": "MIDAS / mixed-frequency forecasting",
        "use_for": "Combining monthly, weekly, or daily indicators with quarterly macro outcomes without forcing all data onto one low-frequency calendar.",
        "implementation": "Implemented as U-MIDAS plus shrinkage/restricted variants: OLS on flattened high-frequency lags, Ridge/Lasso regularization for long lag windows, and Almon polynomial lag restrictions.",
        "sources": [
            "https://www.tandfonline.com/doi/abs/10.1080/07474930600972467",
        ],
    },
    "favar_high_dimensional_information": {
        "label": "FAVAR high-dimensional information sets",
        "use_for": "Estimating policy transmission or forecasting when a small VAR omits information contained in many macro indicators.",
        "implementation": "Recorded as a large-information-set upgrade path for policy-transmission cases.",
        "sources": [
            "https://academic.oup.com/qje/article/120/1/387/1931468",
            "https://www.federalreserve.gov/pubs/feds/2004/200403/200403pap.pdf",
        ],
    },
    "large_bayesian_var": {
        "label": "Large Bayesian VAR with shrinkage",
        "use_for": "Forecasting and structural analysis with many macro and sectoral variables while controlling parameter proliferation.",
        "implementation": "Recorded as a forecasting and structural-analysis upgrade path; not estimated in the lightweight workflow.",
        "sources": [
            "https://ideas.repec.org/a/jae/japmet/v25y2010i1p71-92.html",
        ],
    },
    "tvp_svar_stochastic_volatility": {
        "label": "Time-varying parameter SVAR with stochastic volatility",
        "use_for": "Studying regime changes, evolving shock transmission, and changing volatility in macro time series.",
        "implementation": "Implemented as a lightweight rolling VAR(1) parameter path with residual-volatility proxies through `tvp_svar_stochastic_volatility_diagnostic`; a full Bayesian Gibbs/state-space estimator remains an upgrade path.",
        "sources": [
            "https://academic.oup.com/restud/article/72/3/821/1556589",
        ],
    },
    "sahm_rule": {
        "label": "Sahm-rule-style recession signal",
        "use_for": "Detecting recession risk from unemployment-rate deterioration.",
        "implementation": "Three-month unemployment average minus the minimum three-month average over the prior 12 months; 0.5 pp threshold.",
        "sources": [
            "https://fred.stlouisfed.org/series/SAHMREALTIME",
        ],
    },
    "taylor_rule": {
        "label": "Taylor-rule-style policy gap",
        "use_for": "Comparing actual policy rates with an inflation/slack reaction-rule diagnostic.",
        "implementation": "Implemented in backward-looking and forward-looking forms: the extended tool uses inflation expectations and interest-rate smoothing to reflect policy inertia.",
        "sources": [
            "https://www.bu.edu/econ/files/2011/01/TaylorRule.pdf",
        ],
    },
    "time_varying_neutral_rate_rule": {
        "label": "Time-varying r-star policy-rule diagnostic",
        "use_for": "Assessing policy restrictiveness when the neutral real rate moves over time rather than staying fixed.",
        "implementation": "Implemented through `time_varying_neutral_rate_policy_gap`, which combines expected inflation, policy inertia, slack, and a dated r-star proxy such as HLWREALRT.",
        "sources": [
            "https://www.newyorkfed.org/research/policy/rstar",
            "https://fred.stlouisfed.org/series/HLWREALRT",
        ],
    },
    "local_projections": {
        "label": "Local projections",
        "use_for": "Impulse-response style analysis without committing to a full VAR dynamic structure.",
        "implementation": "The project builds horizon-specific design matrices, estimates OLS local projections with HAC inference, and can estimate LP-IV responses when an external instrument is supplied.",
        "sources": [
            "https://www.aeaweb.org/articles?id=10.1257/0002828053828518",
            "https://www.frbsf.org/research-and-insights/publications/working-papers/2024/08/local-projections/",
        ],
    },
    "local_projection_iv": {
        "label": "Local projections with external instruments",
        "use_for": "Estimating causal impulse-response paths when the observed policy move is endogenous but an external shock instrument is available.",
        "implementation": "Implemented through `local_projection_iv_irf`, which combines horizon-specific LP design matrices with `run_iv_2sls`, first-stage relevance, Anderson-Rubin weak-IV diagnostics, and moving-block-bootstrap joint confidence bands.",
        "sources": [
            "https://www.aeaweb.org/articles?id=10.1257/0002828053828518",
            "https://www.aeaweb.org/articles?id=10.1257/aer.20110279",
        ],
    },
    "proxy_svar": {
        "label": "Proxy SVAR / external-instrument identification",
        "use_for": "Causal monetary-policy transmission when a credible external shock instrument is available.",
        "implementation": "Recorded as the recommended upgrade path for the local-projection transmission case; not estimated without an external shock series.",
        "sources": [
            "https://www.aeaweb.org/articles?id=10.1257/aer.20110279",
            "https://www.federalreserve.gov/econres/feds/files/2018129pap.pdf",
        ],
    },
    "high_frequency_identification": {
        "label": "High-frequency identification around policy announcements",
        "use_for": "Constructing monetary-policy surprises from asset-price movements in narrow windows around central bank announcements.",
        "implementation": "Implemented in the offline transmission workflow as an illustrative high-frequency monetary-policy surprise series used as an LP-IV instrument with weak-IV diagnostics and joint IRF bands; production use should replace it with validated futures, OIS, SOFR, or Treasury event-window surprises.",
        "sources": [
            "https://www.aeaweb.org/articles?id=10.1257%2Fmac.20130329",
        ],
    },
    "time_varying_proxy_var_reliability": {
        "label": "Bayesian proxy VAR with time-varying instrument reliability",
        "use_for": "Assessing whether high-frequency external instruments remain reliable across policy regimes.",
        "implementation": "Recorded as an advanced identification diagnostic; not implemented in the compact demo.",
        "sources": [
            "https://www.bundesbank.de/en/publications/research/discussion-papers/high-frequency-instruments-with-time-varying-reliability-understanding-identification-in-macroeconomics-974504",
        ],
    },
    "new_keynesian_phillips_curve": {
        "label": "New Keynesian Phillips Curve framing",
        "use_for": "Separating inflation persistence, slack, expectations, and supply shocks.",
        "implementation": "Implemented as a reduced-form NKPC proxy decomposition using inflation expectations, unemployment-gap slack, and supply-pressure proxies; not claimed as a fully structural NKPC estimate.",
        "sources": [
            "https://www.nber.org/papers/w11197",
        ],
    },
    "estimated_nkpc_parameters": {
        "label": "Estimated reduced-form NKPC parameters",
        "use_for": "Estimating beta, kappa, and supply-shock coefficients rather than hard-coding NKPC decomposition weights.",
        "implementation": "Implemented through `estimate_nkpc_parameters`, which aligns inflation, expectations, slack, and supply-pressure proxies and estimates the reduced-form NKPC with HAC inference.",
        "sources": [
            "https://www.nber.org/papers/w11197",
        ],
    },
    "rank_hank_channel_diagnostic": {
        "label": "RANK/HANK transmission-channel diagnostic",
        "use_for": "Distinguishing intertemporal-substitution, financial-accelerator, and liquidity-constrained household channels in monetary-transmission memos.",
        "implementation": "Implemented as a diagnostic layer that combines credit-spread pressure, bank-lending growth, and labor-market slack; it is not a full HANK structural solver.",
        "sources": [
            "https://www.nber.org/papers/w25020",
        ],
    },
    "gdp_gdi_statistical_discrepancy": {
        "label": "GDP-GDI statistical discrepancy",
        "use_for": "Real-time nowcasting diagnostics when expenditure-side GDP and income-side GDI tell different stories about activity.",
        "implementation": "Implemented as a real-time growth-gap diagnostic comparing annualized real GDP and real GDI growth.",
        "sources": [
            "https://www.bea.gov/resources/methodologies/nipa-handbook",
        ],
    },
    "hank_transmission": {
        "label": "HANK-style transmission channels",
        "use_for": "Interpreting monetary policy through heterogeneous household balance sheets, marginal propensities to consume, and income exposure.",
        "implementation": "Included as a structural interpretation reference; not implemented as a full HANK solver.",
        "sources": [
            "https://www.nber.org/papers/w25020",
        ],
    },
    "sequence_space_jacobian": {
        "label": "Sequence-space Jacobian methods",
        "use_for": "Solving and estimating heterogeneous-agent macro models with aggregate shocks and transition dynamics.",
        "implementation": "Recorded as the computational upgrade path for HANK-style workflows.",
        "sources": [
            "https://straub.scholars.harvard.edu/publications/using-sequence-space-solve-and-estimate-heterogeneous-agent-models",
            "https://www.nber.org/programs-projects/projects-and-centers/8615-frontier-sequence-space-methods-heterogeneous-agent-models",
        ],
    },
    "macro_text_embeddings": {
        "label": "Central-bank text embeddings and topic models",
        "use_for": "Measuring policy communication, inflation-risk language, and regime shifts from statements, minutes, speeches, and press conferences.",
        "implementation": "Implemented through `finbert_policy_sentiment` and `textual_policy_surprise`, with optional Hugging Face/SentenceTransformer backends and deterministic lexical fallbacks. The monetary-transmission workflow can pass textual surprise into LP-IV as a communication shock instrument.",
        "sources": [
            "https://www.sciencedirect.com/science/article/pii/S0022199625000571",
            "https://arxiv.org/abs/2109.10058",
        ],
    },
    "communication_market_expectations_gap": {
        "label": "Central-bank communication versus market expectations",
        "use_for": "Comparing hawkish/dovish communication shocks with market-implied policy-rate expectation moves around policy dates.",
        "implementation": "Implemented through `communication_market_expectations_gap`, which standardizes communication shocks and market-rate changes, then reports their gap and correlation.",
        "sources": [
            "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm",
            "https://fred.stlouisfed.org/series/DGS2",
        ],
    },
    "financial_conditions_leading_signal": {
        "label": "Financial conditions leading signal",
        "use_for": "Tracking whether credit and market conditions are tightening before real activity and labor-market indicators deteriorate.",
        "implementation": "Implemented through `financial_conditions_leading_signal`, which evaluates the level, change, and z-score of an FCI such as NFCI alongside unemployment and activity proxies.",
        "sources": [
            "https://fred.stlouisfed.org/series/NFCI",
            "https://www.chicagofed.org/research/data/nfci/current-data",
        ],
    },
    "machine_learning_macro_forecasting": {
        "label": "Machine learning macro forecasting",
        "use_for": "High-dimensional nonlinear forecasting, variable attribution, and forecast comparison against econometric benchmarks.",
        "implementation": "Recorded as a forecasting extension; production use would require strict pseudo-out-of-sample validation and interpretability checks.",
        "sources": [
            "https://arxiv.org/abs/2510.11008",
            "https://arxiv.org/abs/2407.03595",
        ],
    },
    "causal_machine_learning_macro": {
        "label": "Causal machine learning for macroeconomics",
        "use_for": "Estimating heterogeneous policy effects or robust causal targets when macro panels and nonlinear controls are available.",
        "implementation": "Recorded as a research-design extension; not used for causal claims without an identification strategy.",
        "sources": [
            "https://www2.eecs.berkeley.edu/Pubs/TechRpts/2024/EECS-2024-168.html",
        ],
    },
    "panel_fixed_effects_clustered": {
        "label": "Panel fixed effects with clustered standard errors",
        "use_for": "Cross-country, cross-state, or regional macro panels where unit heterogeneity and common time shocks must be absorbed.",
        "implementation": "Implemented through `run_panel_fe_ols`, which adds entity and time fixed effects and reports one-way clustered covariance by entity or a selected cluster column.",
        "sources": [
            "https://www.aeaweb.org/articles?id=10.1257/jep.24.2.31",
        ],
    },
    "synthetic_control_macro_policy": {
        "label": "Synthetic control for macro policy evaluation",
        "use_for": "Evaluating country, state, or region-level policy interventions when a treated unit can be compared with a donor pool.",
        "implementation": "Recorded as a quasi-experimental extension for fiscal, regional, or policy-regime case studies.",
        "sources": [
            "https://www.aeaweb.org/articles?id=10.1257%2Fjel.20191450",
        ],
    },
    "distributional_national_accounts": {
        "label": "Distributional National Accounts",
        "use_for": "Linking aggregate national income to household or quantile-level distributional outcomes.",
        "implementation": "Recorded as a distributional-macro extension; production use would require microdata, tax data, survey data, and national-account reconciliation.",
        "sources": [
            "https://www.nber.org/papers/w22945",
        ],
    },
    "agent_based_macro": {
        "label": "Agent-based macroeconomic models",
        "use_for": "Studying endogenous fluctuations, networks, financial fragility, and bounded-rationality mechanisms outside representative-agent equilibrium models.",
        "implementation": "Recorded as a computational extension; not implemented as a full simulation environment.",
        "sources": [
            "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3112074",
            "https://www.sciencedirect.com/science/article/pii/S0167268112002806",
        ],
    },
    "climate_macro_scenarios": {
        "label": "Climate macro-financial scenario analysis",
        "use_for": "Assessing macroeconomic and financial risks from transition pathways, physical climate risks, and disorderly adjustment scenarios.",
        "implementation": "Recorded as a scenario-analysis extension; production use would connect IAM/NGFS scenario data with macro and financial indicators.",
        "sources": [
            "https://www.ngfs.net/sites/default/files/media/2024/01/16/ngfs_scenarios_technical_documentation_phase_iv_2023.pdf",
        ],
    },
    "dsge_reference": {
        "label": "DSGE reference model",
        "use_for": "Structural forecasting and policy counterfactual framing.",
        "implementation": "Included as research context; not implemented as a full structural solver.",
        "sources": [
            "https://www.newyorkfed.org/research/policy/dsge",
            "https://www.federalreserve.gov/econres/us-models-about.htm",
        ],
    },
    "structural_nk_dsge_solver": {
        "label": "Structural New Keynesian DSGE solver",
        "use_for": "Producing calibrated structural IRFs for output gap, inflation, and the policy rate under a three-equation New Keynesian model.",
        "implementation": "Implemented through `structural_nk_dsge_solver`, a lightweight NK fixed-point IRF solver with an optional SciPy generalized-Schur/QZ Blanchard-Kahn root-count diagnostic; full Klein/gensys state-space solution remains an upgrade path.",
        "sources": [
            "https://www.jstor.org/stable/1912186",
            "https://www.sciencedirect.com/science/article/pii/S0165188900000457",
        ],
    },
}

METHOD_STATUS = {
    "dynamic_factor_nowcast": "implemented",
    "gdpnow_style_nowcast": "scaffold",
    "mixed_frequency_midas": "implemented",
    "favar_high_dimensional_information": "scaffold",
    "large_bayesian_var": "scaffold",
    "tvp_svar_stochastic_volatility": "implemented",
    "sahm_rule": "implemented",
    "taylor_rule": "implemented",
    "time_varying_neutral_rate_rule": "implemented",
    "local_projections": "implemented",
    "local_projection_iv": "implemented",
    "proxy_svar": "scaffold",
    "high_frequency_identification": "implemented",
    "time_varying_proxy_var_reliability": "reference",
    "new_keynesian_phillips_curve": "implemented",
    "estimated_nkpc_parameters": "implemented",
    "rank_hank_channel_diagnostic": "implemented",
    "gdp_gdi_statistical_discrepancy": "implemented",
    "hank_transmission": "reference",
    "sequence_space_jacobian": "reference",
    "macro_text_embeddings": "implemented",
    "communication_market_expectations_gap": "implemented",
    "financial_conditions_leading_signal": "implemented",
    "machine_learning_macro_forecasting": "scaffold",
    "causal_machine_learning_macro": "scaffold",
    "panel_fixed_effects_clustered": "implemented",
    "synthetic_control_macro_policy": "scaffold",
    "distributional_national_accounts": "reference",
    "agent_based_macro": "reference",
    "climate_macro_scenarios": "reference",
    "dsge_reference": "reference",
    "structural_nk_dsge_solver": "implemented",
}

METHOD_CATEGORIES = {
    "dynamic_factor_nowcast": "forecasting",
    "gdpnow_style_nowcast": "forecasting",
    "mixed_frequency_midas": "forecasting",
    "favar_high_dimensional_information": "forecasting and transmission",
    "large_bayesian_var": "forecasting and structural time series",
    "tvp_svar_stochastic_volatility": "structural time series",
    "sahm_rule": "recession diagnostics",
    "taylor_rule": "policy diagnostics",
    "time_varying_neutral_rate_rule": "policy diagnostics",
    "local_projections": "policy transmission",
    "local_projection_iv": "policy transmission and structural identification",
    "proxy_svar": "structural identification",
    "high_frequency_identification": "structural identification",
    "time_varying_proxy_var_reliability": "identification diagnostics",
    "new_keynesian_phillips_curve": "inflation and structural interpretation",
    "estimated_nkpc_parameters": "inflation and structural interpretation",
    "rank_hank_channel_diagnostic": "policy transmission",
    "gdp_gdi_statistical_discrepancy": "nowcasting diagnostics",
    "hank_transmission": "heterogeneous-agent macro",
    "sequence_space_jacobian": "heterogeneous-agent computation",
    "macro_text_embeddings": "text-as-data",
    "communication_market_expectations_gap": "text-as-data and market expectations",
    "financial_conditions_leading_signal": "recession and transmission diagnostics",
    "machine_learning_macro_forecasting": "forecasting",
    "causal_machine_learning_macro": "causal inference",
    "panel_fixed_effects_clustered": "panel econometrics",
    "synthetic_control_macro_policy": "quasi-experimental policy evaluation",
    "distributional_national_accounts": "distributional macro",
    "agent_based_macro": "computational macro",
    "climate_macro_scenarios": "scenario analysis",
    "dsge_reference": "structural macro",
    "structural_nk_dsge_solver": "structural macro",
}

METHOD_IDENTIFICATION = {
    "dynamic_factor_nowcast": "predictive latent-factor signal; not causal",
    "gdpnow_style_nowcast": "predictive accounting bridge from expenditure components; not causal",
    "mixed_frequency_midas": "predictive mixed-frequency bridge estimated as U-MIDAS, regularized MIDAS, or restricted Almon MIDAS; not causal",
    "favar_high_dimensional_information": "structural only after shock identification is added",
    "large_bayesian_var": "forecasting or structural analysis depending on restrictions and shocks",
    "tvp_svar_stochastic_volatility": "rolling time-varying coefficients are diagnostic unless structural restrictions identify shocks",
    "sahm_rule": "threshold diagnostic; not a causal model",
    "taylor_rule": "policy-rule diagnostic; not an estimated central-bank reaction function",
    "time_varying_neutral_rate_rule": "policy-rule diagnostic conditional on a measured r-star proxy; not an optimal-policy prescription",
    "local_projections": "causal only with an externally identified shock or valid controls",
    "local_projection_iv": "external-instrument identification if relevance, exogeneity, and exclusion restrictions hold",
    "proxy_svar": "external-instrument identification if relevance and exogeneity hold",
    "high_frequency_identification": "monetary surprise identification from narrow announcement windows",
    "time_varying_proxy_var_reliability": "Bayesian diagnostic for instrument reliability across regimes",
    "new_keynesian_phillips_curve": "reduced-form diagnostic unless expectations, slack, and shock restrictions support structural interpretation",
    "estimated_nkpc_parameters": "reduced-form OLS coefficient estimates; structural NKPC claims require expectation timing and cost-push identification",
    "rank_hank_channel_diagnostic": "channel diagnostic; structural RANK/HANK claims require an explicit model and identified policy shocks",
    "gdp_gdi_statistical_discrepancy": "measurement diagnostic; not causal and not an official nowcast",
    "hank_transmission": "structural interpretation through heterogeneous household channels",
    "sequence_space_jacobian": "computational solution and estimation framework, not an identification design by itself",
    "macro_text_embeddings": "measurement of communication states; causal claims require separate design",
    "communication_market_expectations_gap": "communication measurement compared with market-pricing moves; causal market impact requires high-frequency event-window identification",
    "financial_conditions_leading_signal": "predictive/monitoring signal; not a structural recession or credit-supply shock model",
    "machine_learning_macro_forecasting": "predictive model validated by pseudo-out-of-sample performance",
    "causal_machine_learning_macro": "heterogeneous effects under an explicit causal estimand and identifying assumptions",
    "panel_fixed_effects_clustered": "conditional association or causal effect only after a panel identification design is supplied",
    "synthetic_control_macro_policy": "quasi-experimental counterfactual if donor pool and pre-trends are credible",
    "distributional_national_accounts": "measurement and reconciliation framework; causal analysis is downstream",
    "agent_based_macro": "simulation-based mechanism design; identification requires calibration or estimation discipline",
    "climate_macro_scenarios": "scenario and stress-test framework; not point forecast identification",
    "dsge_reference": "structural interpretation from equilibrium restrictions and estimated shocks",
    "structural_nk_dsge_solver": "structural interpretation conditional on the three-equation NK model, calibration, and determinacy",
}

METHOD_REQUIRED_DATA = {
    "dynamic_factor_nowcast": ["monthly indicators", "release calendar", "target GDP or activity series"],
    "gdpnow_style_nowcast": ["expenditure components", "trade", "investment", "inventories", "GDP target"],
    "mixed_frequency_midas": ["low-frequency target", "higher-frequency predictors", "publication timing"],
    "favar_high_dimensional_information": ["large macro panel", "policy instrument", "shock or restriction set"],
    "large_bayesian_var": ["multi-series macro panel", "forecast target", "shrinkage prior"],
    "tvp_svar_stochastic_volatility": ["macro time series", "long sample", "shock restrictions"],
    "sahm_rule": ["unemployment rate"],
    "taylor_rule": ["policy rate", "inflation or expected inflation", "lagged policy rate", "slack proxy", "neutral-rate assumption"],
    "time_varying_neutral_rate_rule": ["policy rate", "expected inflation", "lagged policy rate", "slack proxy", "time-varying r-star series"],
    "local_projections": ["outcome series", "shock series", "controls", "horizons"],
    "local_projection_iv": ["outcome series", "endogenous shock series", "external instrument", "controls", "horizons"],
    "proxy_svar": ["VAR variables", "external instrument", "sample alignment"],
    "high_frequency_identification": ["announcement calendar", "asset-price surprises", "policy event windows"],
    "time_varying_proxy_var_reliability": ["external instruments", "macro VAR variables", "regime or time variation"],
    "new_keynesian_phillips_curve": ["inflation", "slack", "expectations", "cost-push controls"],
    "estimated_nkpc_parameters": ["inflation", "expectations", "slack or marginal-cost proxy", "supply-pressure proxy", "aligned sample"],
    "rank_hank_channel_diagnostic": ["policy rate or shock proxy", "credit spread", "bank lending", "labor-market slack"],
    "gdp_gdi_statistical_discrepancy": ["real GDP", "real GDI", "release timing"],
    "hank_transmission": ["household heterogeneity", "income and balance-sheet data", "policy shock"],
    "sequence_space_jacobian": ["model blocks", "calibration or estimation targets", "aggregate shocks"],
    "macro_text_embeddings": ["policy documents", "text timestamps", "optional classifier or embedding model"],
    "communication_market_expectations_gap": ["policy documents or communication shocks", "policy dates", "market expectation proxy"],
    "financial_conditions_leading_signal": ["financial conditions index", "unemployment", "activity proxy"],
    "machine_learning_macro_forecasting": ["feature panel", "forecast target", "rolling validation window"],
    "causal_machine_learning_macro": ["panel data", "treatment or shock", "controls", "causal estimand"],
    "panel_fixed_effects_clustered": ["panel rows", "outcome", "regressors", "entity id", "time id", "cluster id"],
    "synthetic_control_macro_policy": ["treated unit", "donor pool", "pre-treatment outcomes"],
    "distributional_national_accounts": ["national accounts", "tax or survey microdata", "distributional weights"],
    "agent_based_macro": ["agent rules", "network or market structure", "calibration targets"],
    "climate_macro_scenarios": ["scenario pathways", "macro-financial variables", "sector exposures"],
    "dsge_reference": ["structural equations", "priors or calibration", "macro observables"],
    "structural_nk_dsge_solver": ["NK model parameters", "policy rule parameters", "shock calibration", "horizon"],
}

METHOD_NEXT_STEPS = {
    "dynamic_factor_nowcast": "Add vintage release calendars, estimated observation-noise parameters, and pseudo-out-of-sample forecast validation.",
    "gdpnow_style_nowcast": "Map BEA expenditure subcomponents into a formal bridge equation with release timing.",
    "mixed_frequency_midas": "Add rolling pseudo-out-of-sample validation, lag-length selection, and forecast-combination comparisons across OLS, Ridge, Lasso, and Almon MIDAS.",
    "favar_high_dimensional_information": "Add PCA factor extraction and compare impulse responses with a small VAR.",
    "large_bayesian_var": "Add Minnesota-style priors and rolling forecast evaluation.",
    "tvp_svar_stochastic_volatility": "Replace the rolling proxy with a Bayesian state-space/Gibbs estimator and compare regime-specific impulse responses.",
    "sahm_rule": "Evaluate real-time vintages and threshold sensitivity.",
    "taylor_rule": "Compare inflation-expectation proxies and report sensitivity to smoothing parameters around 0.8 to 0.9.",
    "time_varying_neutral_rate_rule": "Compare HLWREALRT with alternative r-star estimates, vintages, and neutral-rate uncertainty bands.",
    "local_projections": "Add bootstrap or joint confidence bands and compare OLS LP with LP-IV responses.",
    "local_projection_iv": "Replace illustrative instruments with validated high-frequency futures/OIS/SOFR surprises, compare block-bootstrap settings, and report over-identification diagnostics when multiple instruments exist.",
    "proxy_svar": "Connect a validated high-frequency instrument and report first-stage relevance plus weak-IV robust inference.",
    "high_frequency_identification": "Replace the offline sample surprise with a live announcement-window loader, release-calendar validation, and multiple-asset surprise decomposition.",
    "time_varying_proxy_var_reliability": "Add regime-varying instrument reliability diagnostics.",
    "new_keynesian_phillips_curve": "Estimate a formal NKPC with alternative expectation proxies and cost-push controls.",
    "estimated_nkpc_parameters": "Add longer samples, SPF expectations, import-price or commodity shocks, and lagged-inflation robustness.",
    "rank_hank_channel_diagnostic": "Connect household balance-sheet or survey microdata and compare with a sequence-space HANK model.",
    "gdp_gdi_statistical_discrepancy": "Add release-vintage tracking and compare nowcast errors when GDP and GDI diverge.",
    "hank_transmission": "Connect a sequence-space solver or external HANK model package.",
    "sequence_space_jacobian": "Define model blocks and expose Jacobian-based transition dynamics as an advanced module.",
    "macro_text_embeddings": "Cache optional transformer models locally, validate text shocks against policy events, and compare classifier, embedding, and topic-model measures.",
    "communication_market_expectations_gap": "Replace DGS2 meeting-to-meeting changes with narrow-window futures or OIS surprises around announcements.",
    "financial_conditions_leading_signal": "Compare NFCI with ANFCI, G-FCI, credit spreads, and out-of-sample recession monitoring performance.",
    "machine_learning_macro_forecasting": "Add rolling-window evaluation, baseline benchmarks, and feature attribution.",
    "causal_machine_learning_macro": "Define treatment timing, nuisance models, and orthogonal score diagnostics.",
    "panel_fixed_effects_clustered": "Add two-way clustering, Driscoll-Kraay inference, and event-study diagnostics for richer panel applications.",
    "synthetic_control_macro_policy": "Add donor-pool selection, pre-trend diagnostics, and placebo tests.",
    "distributional_national_accounts": "Connect external microdata and document reconciliation assumptions.",
    "agent_based_macro": "Add a simulation engine and calibration diagnostics.",
    "climate_macro_scenarios": "Connect NGFS-style scenario data and sectoral exposure mappings.",
    "dsge_reference": "Connect to a structural solver such as Dynare or a Python state-space implementation.",
    "structural_nk_dsge_solver": "Upgrade the QZ diagnostic into a full Klein/gensys state-space solution with estimation/calibration interface and shock decomposition.",
}


def _enrich_method(method_id: str, method: dict[str, object]) -> dict[str, object]:
    enriched = dict(method)
    enriched["status"] = METHOD_STATUS[method_id]
    enriched["category"] = METHOD_CATEGORIES[method_id]
    enriched["identification"] = METHOD_IDENTIFICATION[method_id]
    enriched["required_data"] = METHOD_REQUIRED_DATA[method_id]
    enriched["next_step"] = METHOD_NEXT_STEPS[method_id]
    enriched["frontier"] = enriched["status"] in {"scaffold", "reference"} and method_id not in {
        "gdpnow_style_nowcast",
        "sahm_rule",
        "taylor_rule",
    }
    return enriched


def list_research_methods() -> dict[str, dict[str, object]]:
    return {
        method_id: _enrich_method(method_id, method)
        for method_id, method in RESEARCH_METHODS.items()
    }
