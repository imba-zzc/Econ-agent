# MCP Client Configuration

For the complete setup guide, see [`docs/mcp_skill_setup.md`](mcp_skill_setup.md).

Example local server command:

```json
{
  "mcpServers": {
    "econ-research": {
      "command": "python",
      "args": ["-m", "econ_mcp_server"],
      "env": {
        "FRED_API_KEY": "your_fred_key",
        "MACRO_AGENT_OUTPUT_DIR": "./outputs"
      }
    }
  }
}
```

Install the package in the same Python environment used by the MCP client:

```powershell
python -m pip install -e .
```

A copyable client template is also available at:

```text
config/mcp.example.json
```

For local demonstrations that do not require an MCP client, use:

```powershell
python app\run_macro_agent.py --case-id inflation_disinflation_2022 --output-dir outputs
python evals\run_eval.py --case-id inflation_disinflation_2022 --artifact-root outputs
```
