# Advanced Econometric Engines

Macro AI Lab keeps the default installation lightweight, but the MCP server now
exposes an `econometrics_engine_status` tool so users can see which optional
advanced engines are available.

## Optional Extras

```powershell
python -m pip install -e ".[econometrics]"
python -m pip install -e ".[text-embeddings]"
python -m pip install -e ".[julia-bridge]"
```

## Engine Roles

| Extra | Packages | Intended use |
| --- | --- | --- |
| `econometrics` | `numpy`, `scipy`, `statsmodels` | ADF stationarity tests, larger regression designs, state-space models, Kalman-filtered dynamic factors, VAR-family extensions |
| `text-embeddings` | `sentence-transformers`, `transformers` | Sentence-BERT policy text embeddings, FinBERT-style sentiment pipelines |
| `julia-bridge` | `juliacall` | Bridge to Julia macroeconometrics or Bayesian state-space packages |

## Current Boundary

The base package now includes lightweight, dependency-free implementations for
LP-IV, a Kalman-filtered one-factor nowcast, regularized/restricted MIDAS, a
rolling TVP-SVAR-SV proxy, and a compact three-equation New Keynesian DSGE
solver. It still does not claim full MCMC Bayesian VAR, Bayesian TVP-SVAR-SV,
HANK, or large-scale estimated DSGE estimation. Those remain external-engine
upgrade paths unless a validated backend is connected.

## Recommended Upgrade Paths

- Dynamic factor nowcasting: use `dynamic_factor_nowcast` for the lightweight
  one-factor Kalman filter, then connect `statsmodels` state-space dynamic
  factor models and compare pseudo-out-of-sample accuracy for production work.
- Stationarity diagnostics: use `run_stationarity_test` after installing the
  `econometrics` extra; it calls statsmodels' Augmented Dickey-Fuller test.
- MIDAS: use `umidas_bridge_estimate` in the base package for unrestricted OLS,
  Ridge/Lasso shrinkage, or restricted Almon lag polynomials, then add rolling
  validation.
- Macro panels: use `run_panel_fe_ols` for two-way fixed effects with clustered
  standard errors; add two-way clustering or Driscoll-Kraay for richer panels.
- BVAR: connect a Minnesota-prior or hierarchical-prior Bayesian VAR estimator
  and report rolling forecast performance.
- TVP-SVAR-SV: use the base rolling proxy for a quick regime-dependence
  diagnostic, then connect a Gibbs sampler or Julia/R/Matlab state-space backend
  and report convergence diagnostics for production use.
- Structural DSGE: use `structural_nk_dsge_solver` as a compact NK benchmark,
  then connect Dynare, gensys/Klein, or a Python generalized-Schur solver for
  larger linear rational-expectations systems.
- Text embeddings: use `hawkish_dovish_index(..., use_embeddings=True)` after
  installing `text-embeddings`, or pass a cloud provider for lightweight API
  embeddings when local models are not available. Validate the index against
  hand-coded FOMC samples or market-implied policy surprises.
- Policy communication shocks: align the hawkish/dovish `shock_series` with
  macro outcomes and estimate local projections with HAC inference.
