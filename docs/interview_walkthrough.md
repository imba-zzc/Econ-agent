# Interview Walkthrough

This walkthrough explains how to present Macro AI Lab as an MCP + Skill macro
research system.

## Three-Minute Version

Macro AI Lab is a reproducible macroeconomic research agent. It combines a
Codex skill with an Econ MCP server. The skill defines the research standard:
preserve the full question, select a method family, state the estimand, document
identification assumptions, produce charts and artifacts, and avoid unsupported
causal claims. The MCP server provides deterministic tools for data retrieval,
transformations, charts, simple econometrics, method registry lookup, and saved
artifacts.

The key design choice is that the agent does not only write a memo. It records
the planning decision, the data manifest, the tool trace, and the method status.
That makes the output auditable: a reader can see which series were used, which
workflow was selected, what the model estimated, and which claims are only
descriptive, predictive, structural, or causal.

## Technical Walkthrough

1. The user provides a macro research brief.
2. `skills/macro-research/SKILL.md` instructs the agent to preserve scope,
   sample window, geography, requested model, robustness checks, and
   identification constraints.
3. `src/econ_mcp_server/workflows/planner.py` maps the question to a workflow.
4. `src/econ_mcp_server/research_registry.py` exposes implemented, scaffolded,
   and reference methods with required data and identification requirements.
5. `src/econ_mcp_server/server.py` exposes MCP tools for FRED/ALFRED, BEA, BLS,
   policy documents, transformations, charts, OLS with Newey-West/HAC
   covariance and Durbin-Watson diagnostics, optional ADF stationarity tests,
   forward-looking and time-varying r-star policy-rule gaps, NKPC proxy
   decomposition and parameter estimation, financial-conditions leading
   signals, GDP-GDI discrepancy diagnostics, local projections, RANK/HANK
   channel diagnostics, U-MIDAS bridge estimation, panel fixed effects with
   clustered standard errors, hawkish/dovish text indexes,
   communication-market expectation gaps, and optional engine status.
6. `app/run_macro_agent.py` generates a memo, chart, data manifest, and tool
   trace under `examples/` or `outputs/`.
7. `evals/run_eval.py` checks generated artifacts, while
   `evals/run_method_selection_eval.py` checks whether research questions map to
   appropriate method families.

## Macroeconomics Walkthrough

Use the monetary-transmission local projection case when the audience wants a
more technical macro example. The report defines:

- The estimand: horizon-specific response coefficient `beta_h`.
- The regression: `y_{t+h} = alpha_h + beta_h shock_t + gamma_h controls_t +
  epsilon_{t+h}`.
- The controls: lagged output growth and unemployment.
- The identification boundary: raw policy-rate changes are not exogenous
  monetary-policy shocks.
- The inference layer: horizon-specific Newey-West/HAC standard errors,
  approximate confidence bands, Durbin-Watson residual diagnostics, and ADF
  stationarity checks when statsmodels is available.
- The channel layer: credit-spread and bank-lending diagnostics that separate
  RANK-style intertemporal substitution from financial-accelerator and
  liquidity-constrained household channels.
- The upgrade path: high-frequency FOMC surprises, external-instrument local
  projections, proxy SVAR, and robust or bootstrap confidence bands.

This framing demonstrates that the project can separate a runnable empirical
scaffold from the stronger assumptions required for causal macroeconomics.

Use the policy-rule and FOMC-language cases when the audience asks about the
latest macro-theory alignment. The policy-rule case shows interest-rate
smoothing and time-varying r-star rather than a fixed neutral-rate assumption.
The FOMC case shows how a communication index can be compared with DGS2 market
pricing, while still stating that causal communication effects need
high-frequency futures or OIS surprises.

## Demo Flow

1. Open `demo/index.html`.
2. Select the monetary-policy transmission case.
3. Show the Agent Decision panel and planner path.
4. Open the Memo tab and point to Method / Model Used, Method Execution Details,
   Identification and Inference, and Model Output.
5. Open the Charts tab and show the local-projection coefficient path with
   approximate bands.
6. Open the Methods tab and explain implemented, scaffold, and reference
   methods.
7. Show the Evals tab or run:

```powershell
python -m unittest discover -s tests
python evals\run_eval.py
python evals\run_method_selection_eval.py
```

## Honest Limitations

- Some frontier methods are cataloged as references rather than fully estimated
  solvers.
- Live economic data requires free API credentials for FRED/ALFRED and BEA.
- Causal claims require valid shocks, instruments, quasi-experimental design, or
  structural restrictions.
- The compact local workflows are designed for reproducibility and demonstration,
  not publication-ready inference without further extensions.
