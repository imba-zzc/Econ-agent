# Agent Design

Macro AI Lab is designed to show a macro research agent that is auditable rather
than opaque. The agent has three layers: planning, deterministic execution, and
research synthesis.

## Agent Loop

```mermaid
flowchart LR
  Brief[Detailed research brief] --> Planner[Planner]
  Planner --> Skill[Macro Research Skill]
  Skill --> MCP[Econ MCP tools]
  MCP --> Artifacts[Report, chart, manifest, trace]
  Artifacts --> Eval[Evaluation checks]
```

## Planning Responsibilities

The planner maps a research brief to a `ResearchPlan`:

- `case_id`: selected workflow
- `topic`: macro topic class
- `required_series`: official economic data series
- `required_tools`: deterministic MCP tools to call
- `required_caveats`: caveats the report must preserve
- `memo_slug`: output report name
- `task_type`: macro task category inferred from the research brief
- `suggested_methods`: method families the agent should consider
- `planner_notes`: routing notes, especially when a recognized task is routed
  to the nearest implemented workflow scaffold

The first entry in every `tool_trace.json` records this decision.

The planner recognizes a broader task taxonomy than the currently implemented
workflow set. For example, fiscal policy, external-sector analysis, financial
conditions, housing, productivity, distributional macro, commodity shocks,
climate macro-financial risk, and global spillovers are classified explicitly
and routed to the closest runnable scaffold. See
[`planner_task_taxonomy.md`](planner_task_taxonomy.md).

## Skill Responsibilities

The macro-research skill gives the language model domain procedure:

- preserve the full research brief
- identify the research scope and sample period
- choose appropriate data sources and transformations
- explain method execution details
- define the estimand or diagnostic object
- state identification assumptions and model boundaries
- report diagnostics such as aligned sample, controls, coefficient path,
  Durbin-Watson, stationarity checks, panel clusters, or component
  contributions
- separate accounting evidence, prediction, correlation, and causality
- include robustness checks and limitations

## MCP Responsibilities

The MCP server performs deterministic work:

- retrieve sample or live economic data
- transform time series
- run lightweight diagnostics
- build local-projection design matrices and estimate compact OLS diagnostics
  with Newey-West/HAC covariance when time-series inference is required
- test stationarity through optional ADF diagnostics
- estimate U-MIDAS bridge regressions and compact two-way fixed-effects panels
  with clustered standard errors
- generate charts
- save artifacts

This design keeps the model responsible for research judgment while keeping data
operations reproducible and testable.

## Why The Tool Trace Matters

The trace makes agent behavior inspectable. A reviewer can see whether the agent:

- chose the expected workflow
- retrieved the required series
- used vintage data when the question required it
- transformed the data before writing conclusions
- stated the estimand and identification status
- recorded model diagnostics in the manifest or report
- generated charts and provenance files

## Evaluation Philosophy

The evaluation runner is deterministic. It checks whether generated artifacts
contain the necessary structure and provenance rather than asking another LLM to
judge prose quality.

The current eval suite checks for research-question preservation, tool use,
method execution details, estimand language, identification discussion, model
diagnostics, robustness checks, and unsupported causal claims.
