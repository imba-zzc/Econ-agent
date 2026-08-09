# Architecture

Macro AI Lab separates intelligence from execution.

## Components

### Macro Research Skill

The skill gives the agent domain procedure:

- how to classify macro questions
- which data sources to consider
- how to structure a research memo
- what caveats and validation checks are required

### Heuristic Planner

`src/econ_mcp_server/workflows/planner.py` maps user questions to workflow
cases. It currently supports inflation decomposition, payroll revisions, FOMC
inflation-language analysis, recession-risk dashboards, GDP nowcast-style
activity assessment, Taylor-rule-style policy diagnostics, and local-projection
monetary-transmission design. This can be replaced by an LLM planner while
preserving the same `ResearchPlan` contract.

### Econ Research MCP Server

The MCP server exposes deterministic tools:

- FRED/ALFRED search and retrieval
- BLS retrieval
- BEA dataset and table retrieval
- World Bank, IMF, OECD SDMX, and Eurostat JSON-stat retrieval
- explainable provider routing with explicit cross-provider fallback mappings
- Federal Reserve policy communication search and retrieval
- time-series transformations
- OLS with classic or Newey-West/HAC covariance and Durbin-Watson diagnostics
- ADF stationarity testing through optional statsmodels
- forward-looking Taylor-rule diagnostics with policy inertia
- time-varying r-star Taylor-rule diagnostics
- reduced-form NKPC pressure decomposition and parameter estimation
- financial-conditions leading signals
- RANK/HANK transmission-channel diagnostics
- GDP-GDI nowcast discrepancy diagnostics
- dynamic-factor nowcasting with a z-score fallback
- U-MIDAS, Ridge/Lasso MIDAS, and restricted Almon MIDAS bridge estimation
- LP-IV/external-instrument local projections with weak-IV and joint-band diagnostics
- compact New Keynesian DSGE IRFs with QZ/Blanchard-Kahn diagnostics
- panel fixed effects with clustered standard errors
- hawkish/dovish policy-language indexes, FinBERT-style local/cloud sentiment
  scoring, textual policy surprises, and communication-market expectation gaps
- optional econometrics and embedding engine status checks
- SVG chart generation
- artifact saving

### Provider Abstraction

`src/econ_mcp_server/providers.py` defines `SeriesResult`, `SeriesMetadata`, and
provider classes. Offline sample data and live FRED/ALFRED retrieval share the
same result shape, which keeps workflows testable without API keys. Live
FRED/ALFRED calls pass through a local TTL cache so repeated sensitivity runs
avoid unnecessary API requests.

The `macro://catalog/data-sources` MCP resource and `list_data_sources` tool
expose source coverage, required credentials, vintage support, and tool names.
Only credential presence is reported; secret values are never returned.

`src/econ_mcp_server/provider_router.py` ranks sources using geography, topic,
frequency, credential readiness, and vintage requirements. Vintage support is a
hard capability constraint: revision-sensitive queries route to ALFRED instead
of silently using latest-available data. Provider-native identifiers remain
explicit, so fallbacks cannot substitute a semantically different series by
guessing. See [`provider_routing.md`](provider_routing.md).

### Local Runner

`app/run_macro_agent.py` runs an end-to-end macro research workflow. It can use
offline sample data for deterministic demonstration, or live FRED data when
`FRED_API_KEY` is configured and `--live` is passed.

### Example Gallery

The repository includes generated examples under `examples/`:

- `inflation_disinflation_2022`
- `payroll_revisions_2023`
- `fomc_inflation_language`
- `recession_risk_dashboard`
- `gdp_nowcast_activity`
- `monetary_policy_rule_gap`
- `monetary_policy_transmission_lp`

### Research Methods

`src/econ_mcp_server/models.py` implements lightweight diagnostics for
dynamic-factor nowcasting, Sahm-rule-style recession monitoring,
Taylor-rule-style policy gaps, forward-looking policy-inertia diagnostics,
time-varying r-star policy gaps, NKPC proxy decompositions and parameter
estimates, financial-conditions leading signals, RANK/HANK channel diagnostics,
GDP-GDI discrepancy checks, regularized/restricted MIDAS bridge estimates,
panel fixed effects, external-instrument local projections, and
local-projection design matrices. The workflow layer also estimates a compact
local-projection transmission example with horizon-specific coefficients,
Newey-West/HAC inference, weak-IV diagnostics, joint confidence bands,
stationarity diagnostics, Durbin-Watson residual checks, and explicit
shock-identification caveats.
The research method registry in `src/econ_mcp_server/research_registry.py`
records source links and model caveats. It now includes frontier reference
methods such as sequence-space Jacobians, high-frequency identification,
Bayesian VARs, FAVAR, mixed-frequency forecasting, central-bank text embeddings,
causal ML, synthetic control, distributional macro, agent-based macro, and
climate macro-financial scenario analysis.

### Evaluation Runner

`evals/run_eval.py` checks generated artifacts against JSONL evaluation cases.
The current checks cover required series, required tools, preserved research
scope, method sections, method execution details, robustness checks, caveats, and
unsupported causal claims. The upgraded checks also require estimand,
identification, and diagnostic content.

### Run Provenance and Integrity

Every completed workflow writes `artifacts/run_manifest.json`. The manifest
records the complete research request, selected case, sample window, effective
data mode, planned provider strategy, runtime fingerprint, Git
revision/execution-tree fingerprint, and the
byte size and SHA-256 digest of the memo, chart, data manifest, and tool trace. Its stable
content-derived `run_id` changes when the request, source revision, or any
artifact changes.

`verify_research_run` and `scripts/verify_research_run.py` validate the request
hash, artifact boundaries, byte sizes, file hashes, and run ID without rerunning
the analysis. See [`reproducibility.md`](reproducibility.md).

### Agent Client

Any MCP-capable agent can connect to the server. The client is responsible for
model choice, conversation state, and final synthesis.

## Design Principle

The model should choose and explain the workflow. Code should fetch data,
calculate transformations, create charts, and save artifacts.

## Extension Points

- Add more provider-specific tools under `src/econ_mcp_server/`.
- Extend policy-document retrieval into a full RAG index for FOMC statements,
  minutes, speeches, and release notes.
- Add eval runners that compare tool traces and memo quality against
  `evals/macro_questions.jsonl`.
