# MCP and Skill Setup

Macro AI Lab has two complementary parts:

- `econ-mcp-server`: deterministic tools for data retrieval, transformations,
  econometrics, charts, method lookup, and artifact saving.
- `skills/macro-research`: instructions that tell an AI agent how to turn a
  macro research question into a rigorous report.

## Install the Package

```powershell
python -m pip install -e .
```

## MCP Server Command

Run the MCP server over stdio:

```powershell
econ-mcp-server
```

Equivalent module form:

```powershell
python -m econ_mcp_server.server
```

## Example MCP Client Configuration

Use `config/mcp.example.json` as a starting point:

```json
{
  "mcpServers": {
    "econ-research": {
      "command": "python",
      "args": ["-m", "econ_mcp_server.server"],
      "env": {
        "FRED_API_KEY": "your_fred_key",
        "BEA_API_KEY": "your_bea_user_id",
        "BLS_API_KEY": "your_bls_registration_key",
        "MACRO_AGENT_OUTPUT_DIR": "./outputs"
      }
    }
  }
}
```

If the client runs from a different working directory, use an absolute path for
`MACRO_AGENT_OUTPUT_DIR`.

## Skill Installation

The skill lives here:

```text
skills/macro-research/SKILL.md
```

Install or copy the `skills/macro-research` folder into the Codex skills
directory used by your agent environment. Once available, the skill should be
used for macroeconomic research questions that require economic data, charts,
method documentation, causal caveats, or reproducible artifacts.

## What the Skill Enforces

The skill asks the agent to:

- Preserve long research briefs.
- Classify the macro topic and select a method family.
- Distinguish the inferred `task_type` from the runnable workflow `case_id`.
- Retrieve data before writing conclusions.
- State the estimand or diagnostic object.
- Explain method execution step by step.
- Separate descriptive, predictive, causal, and structural claims.
- Save memo, chart, manifest, and tool trace artifacts.
- Run validation where possible.

## Useful MCP Tools

- `list_research_methods`
- `fred_search_series`
- `fred_get_series`
- `fred_get_vintage_series`
- `bea_get_data`
- `bls_get_series`
- `search_fed_communications`
- `compare_policy_language`
- `hawkish_dovish_index`
- `finbert_policy_sentiment`
- `textual_policy_surprise`
- `compute_yoy`
- `compute_mom_annualized`
- `composite_activity_score`
- `dynamic_factor_nowcast`
- `sahm_rule_indicator`
- `policy_gap`
- `forward_looking_policy_gap`
- `time_varying_neutral_rate_policy_gap`
- `nkpc_pressure_decomposition`
- `estimate_nkpc_parameters`
- `financial_conditions_leading_signal`
- `communication_market_expectations_gap`
- `transmission_channel_diagnostics`
- `gdp_gdi_discrepancy`
- `local_projection_design`
- `local_projection_iv_irf`
- `structural_nk_dsge_solver`
- `tvp_svar_stochastic_volatility_diagnostic`
- `midas_bridge_design`
- `umidas_bridge_estimate`
- `run_iv_2sls`
- `run_stationarity_test`
- `run_ols`
- `run_panel_fe_ols`
- `econometrics_engine_status`
- `make_line_chart`
- `save_research_artifact`

## Optional Advanced Engines

The base package stays lightweight. Install optional extras only when needed:

```powershell
python -m pip install -e ".[econometrics]"
python -m pip install -e ".[text-embeddings]"
python -m pip install -e ".[julia-bridge]"
```

Use `econometrics_engine_status` to verify which engines are available.

## Troubleshooting

- Missing API key: run in offline sample mode or configure the required
  environment variable.
- No chart artifact: verify that the output directory is writable.
- MCP client cannot start the server: install the package in the same Python
  environment used by the client.
- Causal claim unsupported: add an external shock, valid instrument,
  quasi-experimental design, or structural restrictions before strengthening the
  interpretation.
