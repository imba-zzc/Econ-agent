# Macro AI Lab

[![Tests](https://img.shields.io/badge/tests-81%20passing-brightgreen)](docs/eval_report.md)
[![Eval](https://img.shields.io/badge/artifact%20eval-229%2F229-brightgreen)](docs/eval_report.md)
[![Numeric Eval](https://img.shields.io/badge/numeric%20eval-81%2F81-brightgreen)](docs/eval_report.md)
[![Method Eval](https://img.shields.io/badge/method%20eval-16%2F16-brightgreen)](docs/eval_report.md)
[![Planner Eval](https://img.shields.io/badge/planner%20eval-10%2F10-brightgreen)](docs/eval_report.md)
[![Methods](https://img.shields.io/badge/methods-32%20macro%20methods-informational)](docs/frontier_methods.md)

[English](#en) | [中文](#zh)

<a id="en"></a>
## English

Macro AI Lab is a reference implementation for AI-assisted macroeconomic
research workflows built with Model Context Protocol (MCP) tools and a Codex
Skill.

![Macro AI Lab demo preview](docs/assets/demo-preview.svg)

### Project Showcase

- Static demo: [`demo/index.html`](demo/index.html)
- Interactive runner: [`app/streamlit_app.py`](app/streamlit_app.py)
- Five-minute run guide: [`docs/getting_started.md`](docs/getting_started.md)
- MCP + Skill setup: [`docs/mcp_skill_setup.md`](docs/mcp_skill_setup.md)
- Case studies: [`docs/case_studies/`](docs/case_studies/index.md)
- Frontier methods: [`docs/frontier_methods.md`](docs/frontier_methods.md)
- Method registry table: [`docs/method_registry.md`](docs/method_registry.md)
- Planner task taxonomy: [`docs/planner_task_taxonomy.md`](docs/planner_task_taxonomy.md)
- Advanced econometric engines: [`docs/advanced_engines.md`](docs/advanced_engines.md)
- Agent design: [`docs/agent_design.md`](docs/agent_design.md)
- Architecture diagram: [`docs/assets/architecture.svg`](docs/assets/architecture.svg)
- Provider routing: [`docs/provider_routing.md`](docs/provider_routing.md)
- Evaluation report: [`docs/eval_report.md`](docs/eval_report.md)
- Interview walkthrough: [`docs/interview_walkthrough.md`](docs/interview_walkthrough.md)
- Technical appendix: [`docs/technical_appendix_monetary_transmission.md`](docs/technical_appendix_monetary_transmission.md)
- Example notebooks: [`notebooks/`](notebooks/)
- Public release checklist: [`docs/release_checklist.md`](docs/release_checklist.md)
- Demo recording script: [`docs/demo_script.md`](docs/demo_script.md)

### What This Demonstrates

- A macro research agent can preserve a long research brief instead of reducing
  it to a one-line prompt.
- The agent records its planning decision before calling tools.
- MCP tools produce reproducible data, chart, manifest, and trace artifacts.
- Every completed workflow produces a content-addressed run manifest with input,
  runtime, source-revision, byte-size, and SHA-256 integrity metadata.
- Reports include method execution details, robustness checks, and explicit
  causal caveats.
- Reports define the estimand, identification status, model diagnostics, and
  failure modes for each workflow.
- Monetary-policy, inflation, transmission, and nowcasting workflows include
  forward-looking policy rules, time-varying r-star policy gaps, estimated
  reduced-form NKPC parameters, financial-conditions leading signals,
  communication-market expectation gaps, RANK/HANK channel diagnostics, and
  GDP-GDI discrepancy checks.
- Deterministic evals check provenance, tool use, method sections, estimands,
  identification discussion, diagnostics, and caveats.

### Capability Status

The project is intentionally split between runnable research workflows,
implemented diagnostics, scaffolds, and reference methods. This keeps the
showcase honest: the repository is a strong macro research-agent scaffold, not a
claim that every frontier macro method is already production-grade.

| Level | What is included | Examples | Production caveat |
| --- | --- | --- | --- |
| Runnable workflows | End-to-end memo, chart, manifest, and tool trace generation. | 7 case workflows plus the replication scaffold. | Offline sample mode is for deterministic demos. |
| Implemented diagnostics | Lightweight deterministic calculations exposed through MCP tools. | Taylor-rule gaps, reduced-form NKPC estimates, LP/LP-IV plumbing, Sahm-rule-style signals, GDP-GDI discrepancy. | Validate with live data, vintages, and external packages before publication use. |
| Scaffolds | Method selection, data design, or design-matrix support without full production inference. | Proxy SVAR, synthetic control, macro text embeddings, GDPNow-style nowcasting. | Requires validated data and estimator-specific diagnostics. |
| Reference paths | Research context and upgrade paths. | HANK, sequence-space methods, DSGE/FRB-US references, climate scenarios. | Not implemented as full solvers in this repository. |

The project includes:

- `econ-mcp-server`: a Python MCP server exposing economic data, transformation,
  policy document retrieval, charting, econometrics, and artifact tools.
- `skills/macro-research`: a Codex skill that tells an agent how to turn a
  macro question into a reproducible research report.
- `app/run_macro_agent.py`: a local runner that generates report, chart, manifest,
  and tool trace artifacts.
- `app/streamlit_app.py`: an optional Streamlit interface for running the local
  workflow.
- `src/econ_mcp_server/workflows`: reusable workflow and planning modules for
  the example research cases.
- `src/econ_mcp_server/providers.py`: provider abstraction for sample and live
  time-series data.
- `src/econ_mcp_server/provider_router.py`: explainable provider selection across
  U.S. and international official data sources.
- `config/mcp.example.json`: an example MCP client configuration.
- `examples`: concrete research requests and expected artifacts.
- `evals`: a small benchmark for testing macro research agent behavior.
- `tests`: deterministic tests for the non-LLM core.
- `demo/index.html`: a static example interface for the research workflow.

### Architecture

![Macro AI Lab architecture](docs/assets/architecture.svg)

```mermaid
flowchart LR
  User[User question] --> Planner[Heuristic agent planner]
  Planner --> Skill[Macro Research Skill]
  Skill --> MCP[Econ MCP Server]
  MCP --> Data[Data providers]
  MCP --> Policy[Policy documents]
  MCP --> Charts[Charts]
  MCP --> Artifacts[Artifacts]
  Artifacts --> Eval[Evaluation runner]
```

```text
User research question
  -> Macro Research Skill
      -> plan data, text, charts, and checks
  -> Econ MCP Server
      -> fetch data, transform series, run simple models, save artifacts
  -> Agent client
      -> writes an evidence-grounded research report
```

### Quick Start

For the shortest setup path, see [`docs/getting_started.md`](docs/getting_started.md).

Create an environment and install the package:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

### API Credentials

Live data requests use official public APIs. Configure the credentials as
environment variables before starting the MCP server.

| Provider | Required | How to obtain | Environment variable |
| --- | --- | --- | --- |
| FRED / ALFRED | Yes | Log in to a FRED account and request an API key from the [FRED API Keys](https://fred.stlouisfed.org/docs/api/api_key.html) page. | `FRED_API_KEY` |
| BEA | Yes | Register for a BEA API UserID through the [BEA API signup](https://apps.bea.gov/api/signup/) page. | `BEA_API_KEY` |
| BLS | Optional | The BLS Public Data API supports unregistered public access. Register through the [BLS API registration](https://data.bls.gov/registrationEngine/) page for higher limits. | `BLS_API_KEY` |
| World Bank / IMF / OECD / Eurostat | No | Their public endpoints are queried without repository-managed API keys. | None |

Set credentials for the current PowerShell session:

```powershell
$env:FRED_API_KEY = "your_fred_key"
$env:BEA_API_KEY = "your_bea_user_id"
$env:BLS_API_KEY = "your_bls_registration_key"
```

`BLS_API_KEY` is optional. Omit it if you only need unregistered BLS access.

Live FRED/ALFRED calls use a lightweight local cache by default so repeated
prompt-engineering or sensitivity-analysis runs do not hammer public APIs.
Useful cache knobs:

```powershell
$env:ECON_MCP_CACHE_TTL_SECONDS = "86400"
$env:ECON_MCP_CACHE_DIR = ".cache/econ_mcp_server"
$env:ECON_MCP_DISABLE_CACHE = "0"
```

Run the MCP server over stdio:

```powershell
econ-mcp-server
```

Run deterministic tests:

```powershell
python -m unittest discover -s tests
```

Run the strongest technical demo case:

```powershell
python app\run_macro_agent.py --case-id monetary_policy_transmission_lp --output-dir outputs
```

Run the local workflow with offline sample data:

```powershell
python app\run_macro_agent.py --output-dir outputs
```

Run the local workflow with a long research brief stored in a UTF-8 text file:

```powershell
python app\run_macro_agent.py --question-file research_brief.txt --case-id inflation_disinflation_2022 --output-dir outputs
```

Run the local workflow with live FRED data when `FRED_API_KEY` is configured:

```powershell
python app\run_macro_agent.py --live --output-dir outputs
```

Fail instead of falling back to offline sample data during live runs:

```powershell
python app\run_macro_agent.py --live --strict-live --output-dir outputs
```

Run the fixed-window replication scaffold:

```powershell
python scripts\run_replication_case.py --case monetary_transmission
```

Run the optional Streamlit interface:

```powershell
python -m pip install -e ".[app]"
streamlit run app\streamlit_app.py
```

### Example Interface

Open the static example interface in a browser:

```text
demo/index.html
```

The page includes sample macro research requests, the planner path, MCP tool
trace, memo, chart, artifacts, evaluation checks, and a Method Explorer.

The repository also includes a GitHub Pages workflow at
`.github/workflows/pages.yml` that publishes `demo/index.html` as the static site
entry point. After GitHub Pages is enabled for the repository, the deployed page
URL appears in the workflow deployment summary.

### Example Artifacts

Generated example artifacts are available under:

```text
examples/
  inflation_disinflation_2022/
  payroll_revisions_2023/
  fomc_inflation_language/
  recession_risk_dashboard/
  gdp_nowcast_activity/
  monetary_policy_rule_gap/
  monetary_policy_transmission_lp/
  monetary_policy_transmission_lp/
```

A newly generated workflow output contains:

```text
  memos/*.md
  charts/*.svg
  artifacts/data_manifest.json
  artifacts/tool_trace.json
  artifacts/run_manifest.json
```

Verify that a completed run still matches its recorded inputs and artifact
hashes:

```powershell
python scripts\verify_research_run.py outputs\artifacts\run_manifest.json
```

See [`docs/reproducibility.md`](docs/reproducibility.md) for the provenance
contract, threat model, and verification workflow.

Featured case studies:

- [U.S. Disinflation Since 2022](docs/case_studies/inflation_disinflation_2022.md)
- [Payroll Revisions and Real-Time Labor Analysis](docs/case_studies/payroll_revisions_2023.md)
- [Policy Rule Gap](docs/case_studies/monetary_policy_rule_gap.md)
- [Monetary Transmission Local Projection](docs/case_studies/monetary_policy_transmission_lp.md)
- [High-Frequency Monetary Policy Shock LP-IV Design](docs/case_studies/high_frequency_monetary_policy_shock_lp_iv.md)

Technical extensions:

- [Monetary Transmission Technical Appendix](docs/technical_appendix_monetary_transmission.md)
- [Monetary Transmission Notebook](notebooks/monetary_transmission_lp_demo.ipynb)
- [MIDAS Bridge Notebook](notebooks/midas_bridge_demo.ipynb)

Regenerate them with:

```powershell
python app\run_macro_agent.py --case-id inflation_disinflation_2022 --output-dir examples\inflation_disinflation_2022
python app\run_macro_agent.py --case-id payroll_revisions_2023 --output-dir examples\payroll_revisions_2023
python app\run_macro_agent.py --case-id fomc_inflation_language --output-dir examples\fomc_inflation_language
python app\run_macro_agent.py --case-id recession_risk_dashboard --output-dir examples\recession_risk_dashboard
python app\run_macro_agent.py --case-id gdp_nowcast_activity --output-dir examples\gdp_nowcast_activity
python app\run_macro_agent.py --case-id monetary_policy_rule_gap --output-dir examples\monetary_policy_rule_gap
python app\run_macro_agent.py --case-id monetary_policy_transmission_lp --output-dir examples\monetary_policy_transmission_lp
```

### Evaluation

Run the included evaluation case against generated artifacts:

```powershell
python evals\run_eval.py
```

Run numeric consistency checks between manifests and tool traces:

```powershell
python evals\run_numeric_eval.py
```

Validate artifact schemas:

```powershell
python scripts\validate_artifact_schemas.py
```

Generate the Markdown evaluation report:

```powershell
python evals\generate_eval_report.py
```

Run the method-selection eval:

```powershell
python evals\run_method_selection_eval.py
```

Run the planner task taxonomy eval:

```powershell
python evals\run_planner_eval.py
```

Check the static demo JavaScript:

```powershell
node scripts\check_demo_js.cjs
```

Regenerate the method registry table after registry edits:

```powershell
python scripts\generate_method_registry.py
```

Current benchmark summary: [`docs/eval_report.md`](docs/eval_report.md).

The GitHub Actions workflow at `.github/workflows/test.yml` runs the same core
checks on pull requests and pushes to `main`.

### Research Methods

The workflow layer includes lightweight implementations or references for:

- Dynamic-factor / GDPNow-style nowcasting
- U-MIDAS and mixed-frequency forecasting
- FAVAR and large Bayesian VARs for high-dimensional macro data
- TVP-SVAR with stochastic volatility for regime-change analysis
- Sahm-rule-style recession monitoring
- Taylor-rule-style monetary policy diagnostics with forward-looking smoothing
  and time-varying r-star inputs
- Local-projection monetary-transmission diagnostics with RANK/HANK channel
  proxies
- LP-IV monetary-transmission diagnostics with an illustrative
  high-frequency-policy-surprise instrument
- A lightweight structural New Keynesian DSGE solver for calibrated
  output-gap, inflation, and policy-rate IRFs
- Rolling TVP-SVAR-SV proxy diagnostics for regime-dependent transmission
- Financial-conditions leading indicators for recession and transmission lags
- Panel fixed effects with clustered standard errors
- High-frequency identification around policy announcements
- Proxy SVAR / external-instrument upgrade path for causal transmission
- Time-varying proxy-VAR reliability diagnostics
- New Keynesian Phillips Curve proxy decomposition and reduced-form parameter
  estimation for inflation structure
- HANK-style transmission-channel references
- Sequence-space Jacobian methods for heterogeneous-agent models
- Central-bank text embeddings, topic models, and communication-market
  expectation gap diagnostics
- Machine-learning macro forecasting and causal ML references
- Synthetic control for aggregate policy evaluation
- Distributional National Accounts
- Agent-based macroeconomic models
- Climate macro-financial scenario analysis
- DSGE and FRB/US references for structural policy analysis

Implementation status is explicit:

- Implemented tools: Sahm-rule diagnostics, Taylor-rule-style policy gaps,
  forward-looking policy gaps with interest-rate smoothing, dynamic-factor
  nowcasts with a z-score fallback, GDP-GDI discrepancy diagnostics,
  reduced-form NKPC proxy
  decomposition and parameter estimation, time-varying r-star policy-rule
  gaps, financial-conditions leading signals, RANK/HANK transmission-channel
  diagnostics, local-projection design with Newey-West/HAC inference,
  LP-IV/external-instrument local projections with first-stage diagnostics,
  a compact structural New Keynesian DSGE solver, rolling TVP-SVAR-SV
  coefficient and volatility diagnostics,
  Durbin-Watson residual diagnostics, ADF stationarity checks when
  `statsmodels` is available, U-MIDAS/Ridge/Lasso/Almon MIDAS bridge
  estimation, two-way fixed effects with clustered standard errors, OLS with
  classic or HAC covariance for explicit comparison, hawkish/dovish
  policy-language indexes, FinBERT-style local/cloud sentiment fallbacks,
  communication-market expectation gaps, charts, manifests, and tool traces.
- Scaffolded methods: GDPNow-style bridge logic, FAVAR, large Bayesian VAR,
  proxy SVAR, machine-learning forecasting, causal ML, and synthetic control.
- Reference methods: full HANK solvers, sequence-space Jacobians, full-scale
  generalized-Schur or estimated DSGE systems,
  Distributional National Accounts, agent-based macro, and climate
  macro-financial scenarios.
- Causal or structural claims require the required identification design:
  external shocks, valid instruments, quasi-experimental donor pools, structural
  restrictions, or calibrated/estimated model blocks.

Optional advanced engines can be installed without making the base package
heavy:

```powershell
python -m pip install -e ".[econometrics]"
python -m pip install -e ".[text-embeddings]"
python -m pip install -e ".[julia-bridge]"
```

Use `econometrics_engine_status` to check whether `statsmodels`,
`sentence-transformers`, `transformers`, or a Julia bridge is available.

Method metadata and source links are stored in:

```text
src/econ_mcp_server/research_registry.py
docs/research_methods.md
docs/method_registry.md
```

### Useful MCP Tools

- `list_data_sources`
- `route_economic_data`
- `query_economic_data`
- `world_bank_get_series`
- `imf_get_series`
- `oecd_get_series`
- `eurostat_get_series`
- `fred_search_series`
- `fred_get_series`
- `fred_get_vintage_series`
- `bls_get_series`
- `bea_get_dataset_list`
- `bea_get_parameter_values`
- `bea_get_data`
- `search_fed_communications`
- `retrieve_fed_document`
- `compare_policy_language`
- `hawkish_dovish_index`
- `finbert_policy_sentiment`
- `textual_policy_surprise`
- `list_research_methods`
- `econometrics_engine_status`
- `sahm_rule_indicator`
- `composite_activity_score`
- `dynamic_factor_nowcast`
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
- `compute_yoy`
- `compute_mom_annualized`
- `merge_series`
- `run_ols`
- `run_panel_fe_ols`
- `make_line_chart`
- `save_research_artifact`
- `verify_research_run`

### Skill Usage

The skill lives at:

```text
skills/macro-research/SKILL.md
```

It is designed for Codex-style agents. Install or copy that folder into a Codex
skills directory when you want the agent to automatically apply the macro
research workflow.

### Example Research Request

```text
Research objective: Assess the main drivers of U.S. disinflation since 2022 and
distinguish goods disinflation, shelter lags, and labor-market cooling.

Scope: Use U.S. CPI components and labor-market context from 2021 onward. Treat
latest data as the baseline and explicitly note where vintage data would matter.

Method execution details:
1. Select CPIAUCSL, CPILFESL, CUSR0000SAH1, and CUSR0000SACL1E as the inflation
   accounting block; use UNRATE and CES0500000003 as labor-market context; add
   MICH and GSCPI to discipline expectations and supply-shock interpretation.
2. Convert price indexes into year-over-year inflation rates. If possible, also
   compute monthly annualized inflation to detect turning points.
3. Compare timing and persistence across core goods, shelter, and core CPI.
   Treat early component declines as accounting evidence, not causal
   identification.
4. Run a reduced-form NKPC proxy decomposition with expected inflation,
   unemployment-gap slack, and supply-chain pressure. Interpret it as a
   disciplined proxy, not as a structural NKPC estimate.

Robustness and limitations: Compare CPI with PCE, add market-rent indicators for
shelter lags, compare MICH with SPF or market-implied expectations, and state
where vintage data would matter.

Report requirements: include data and sample, method/model, assumptions and
identification limits, evidence with chart references, robustness checks,
limitations, and next steps.
```

Expected output:

- `outputs/memos/us_disinflation_2022.md`
- `outputs/charts/inflation_components.svg`
- `outputs/artifacts/data_manifest.json`
- `outputs/artifacts/tool_trace.json`

### Sources

The live data tools are designed around official public APIs:

- FRED and ALFRED through the St. Louis Fed API
- BEA API
- BLS API
- World Bank Indicators API
- IMF DataMapper API
- OECD Data Explorer SDMX API
- Eurostat Statistics API
- Federal Reserve Board RSS feeds and official HTML pages

The implementation includes FRED/ALFRED, BLS, BEA, World Bank, IMF, OECD,
Eurostat, and Federal Reserve policy-document adapters. See
[`docs/provider_routing.md`](docs/provider_routing.md) for routing rules and
provider-specific query contracts.

[Back to language switcher](#macro-ai-lab)

<a id="zh"></a>
## 中文

Macro AI Lab 是一个用于 AI 辅助宏观经济研究工作流的参考实现，基于
Model Context Protocol（MCP）工具和 Codex Skill 构建。项目重点展示从
宏观研究问题、研究规划、数据获取、计量估计、稳健性检查到可复现报告输出
的完整链路。

![Macro AI Lab demo preview](docs/assets/demo-preview.svg)

### 项目入口

- 静态 demo：[`demo/index.html`](demo/index.html)
- 交互式 runner：[`app/streamlit_app.py`](app/streamlit_app.py)
- 五分钟运行指南：[`docs/getting_started.md`](docs/getting_started.md)
- MCP + Skill 设置：[`docs/mcp_skill_setup.md`](docs/mcp_skill_setup.md)
- 案例研究：[`docs/case_studies/`](docs/case_studies/index.md)
- 前沿方法库：[`docs/frontier_methods.md`](docs/frontier_methods.md)
- 方法注册表：[`docs/method_registry.md`](docs/method_registry.md)
- Planner 任务分类：[`docs/planner_task_taxonomy.md`](docs/planner_task_taxonomy.md)
- 高级计量引擎：[`docs/advanced_engines.md`](docs/advanced_engines.md)
- Agent 设计：[`docs/agent_design.md`](docs/agent_design.md)
- 架构图：[`docs/assets/architecture.svg`](docs/assets/architecture.svg)
- 评估报告：[`docs/eval_report.md`](docs/eval_report.md)
- 面试讲解稿：[`docs/interview_walkthrough.md`](docs/interview_walkthrough.md)
- 技术附录：[`docs/technical_appendix_monetary_transmission.md`](docs/technical_appendix_monetary_transmission.md)
- 示例 notebooks：[`notebooks/`](notebooks/)
- 发布检查清单：[`docs/release_checklist.md`](docs/release_checklist.md)
- Demo 录屏脚本：[`docs/demo_script.md`](docs/demo_script.md)

### 功能概览

- 支持较长、较严谨的宏观研究 brief，而不是只处理一句话问题。
- Planner 会记录研究任务类型、所需数据、模型路径、识别约束和报告要求。
- MCP 工具会生成可复现的 memo、chart、manifest 和 tool trace。
- 本地投影默认使用 Newey-West/HAC 稳健标准误；OLS 工具保留 classical
  covariance 作为教学和对照选项。
- 货币政策、通胀、传导和 nowcast workflow 支持前瞻性政策规则、时变 r-star
  policy gap、估计型 reduced-form NKPC、金融条件领先信号、央行文本与市场
  预期差、RANK/HANK channel diagnostics 和 GDP-GDI discrepancy checks。
- FOMC 文本分析支持 hawkish/dovish index，并预留 Sentence-BERT / FinBERT
  embedding 路径。
- 方法库区分已实现工具、可运行 scaffold 和仅作为研究参考的方法，避免夸大
  当前实现范围。

### 项目结构

```text
econ-mcp-server
  -> 提供经济数据、政策文本、数据变换、计量估计、图表和 artifact 工具
skills/macro-research
  -> 指导 agent 将宏观研究问题转化为可复现研究流程
app/run_macro_agent.py
  -> 本地 workflow runner，用于生成报告、图表、manifest 和 tool trace
app/streamlit_app.py
  -> 可选的 Streamlit 交互界面
examples
  -> 已生成的示例研究产物
evals
  -> 针对 artifact、方法选择和 planner 的确定性评估
demo/index.html
  -> 静态演示页面
```

### 快速开始

创建环境并安装项目：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

运行 MCP server：

```powershell
econ-mcp-server
```

运行核心测试：

```powershell
python -m unittest discover -s tests
```

运行一个本地研究 workflow：

```powershell
python app\run_macro_agent.py --output-dir outputs
```

运行最能体现计量设计的 local projection 示例：

```powershell
python app\run_macro_agent.py --case-id monetary_policy_transmission_lp --output-dir outputs
```

使用 UTF-8 文本文件输入更长的研究 brief：

```powershell
python app\run_macro_agent.py --question-file research_brief.txt --case-id inflation_disinflation_2022 --output-dir outputs
```

运行可选 Streamlit 界面：

```powershell
python -m pip install -e ".[app]"
streamlit run app\streamlit_app.py
```

### API 凭证

实时数据请求使用官方公共 API。启动 MCP server 前，请将凭证配置为环境变量。

| 数据源 | 是否需要 | 获取方式 | 环境变量 |
| --- | --- | --- | --- |
| FRED / ALFRED | 需要 | 登录 FRED account，并在 [FRED API Keys](https://fred.stlouisfed.org/docs/api/api_key.html) 页面申请 API key。 | `FRED_API_KEY` |
| BEA | 需要 | 通过 [BEA API signup](https://apps.bea.gov/api/signup/) 页面注册 BEA API UserID。 | `BEA_API_KEY` |
| BLS | 可选 | BLS Public Data API 支持未注册公共访问。如需更高调用额度，可通过 [BLS API registration](https://data.bls.gov/registrationEngine/) 页面注册。 | `BLS_API_KEY` |

在当前 PowerShell 会话中设置凭证：

```powershell
$env:FRED_API_KEY = "your_fred_key"
$env:BEA_API_KEY = "your_bea_user_id"
$env:BLS_API_KEY = "your_bls_registration_key"
```

`BLS_API_KEY` 是可选项；如果只使用未注册 BLS 访问，可以不设置。

### 可选高级引擎

基础安装保持轻量。若需要更复杂的宏观计量或文本 embedding，可以安装可选依赖：

```powershell
python -m pip install -e ".[econometrics]"
python -m pip install -e ".[text-embeddings]"
python -m pip install -e ".[julia-bridge]"
```

安装后可以通过 `econometrics_engine_status` 检查 `statsmodels`、
`sentence-transformers`、`transformers` 或 Julia bridge 是否可用。

### 示例产物

已生成的示例产物位于：

```text
examples/
  inflation_disinflation_2022/
  payroll_revisions_2023/
  fomc_inflation_language/
  recession_risk_dashboard/
  gdp_nowcast_activity/
  monetary_policy_rule_gap/
  monetary_policy_transmission_lp/
```

每个示例目录包含：

```text
memos/*.md
charts/*.svg
artifacts/data_manifest.json
artifacts/tool_trace.json
```

重新生成所有主要示例：

```powershell
python app\run_macro_agent.py --case-id inflation_disinflation_2022 --output-dir examples\inflation_disinflation_2022
python app\run_macro_agent.py --case-id payroll_revisions_2023 --output-dir examples\payroll_revisions_2023
python app\run_macro_agent.py --case-id fomc_inflation_language --output-dir examples\fomc_inflation_language
python app\run_macro_agent.py --case-id recession_risk_dashboard --output-dir examples\recession_risk_dashboard
python app\run_macro_agent.py --case-id gdp_nowcast_activity --output-dir examples\gdp_nowcast_activity
python app\run_macro_agent.py --case-id monetary_policy_rule_gap --output-dir examples\monetary_policy_rule_gap
python app\run_macro_agent.py --case-id monetary_policy_transmission_lp --output-dir examples\monetary_policy_transmission_lp
```

### 研究方法

workflow 层包含以下轻量实现或方法引用：

- dynamic-factor / GDPNow 风格 nowcasting
- U-MIDAS 和混合频率预测
- FAVAR 和 large Bayesian VAR 高维宏观数据方法
- TVP-SVAR 和 stochastic volatility 制度变化分析
- Sahm-rule 风格衰退监测
- Taylor-rule 风格货币政策诊断，包括前瞻性预期、利率平滑和时变 r-star
- local projection 货币政策传导诊断，包括 RANK/HANK channel proxies
- LP-IV 货币政策传导诊断，使用示例高频政策 surprise 作为外部工具变量
- 轻量结构 New Keynesian DSGE 求解器，用于校准的产出缺口、通胀和政策利率 IRF
- rolling TVP-SVAR-SV proxy 诊断，用于识别制度变化和传导参数不稳定
- 金融条件领先指标，用于衰退风险和政策传导滞后分析
- 双向固定效应面板模型和聚类标准误
- 政策公告窗口的高频识别
- proxy SVAR / external instrument 识别路径
- time-varying proxy-VAR 工具变量可靠性诊断
- New Keynesian Phillips Curve proxy decomposition 和 reduced-form 参数估计
  通胀结构框架
- HANK 和 sequence-space Jacobian 异质性主体模型方法
- 中央银行文本 embeddings、topic models 和文本-市场预期差诊断
- 机器学习宏观预测、causal ML 和 synthetic control
- Distributional National Accounts
- agent-based macroeconomic models
- climate macro-financial scenario analysis
- DSGE 和 FRB/US 结构政策分析参考

实现状态是显式区分的：

- 已实现工具：Sahm-rule 诊断、Taylor-rule 风格 policy gap、带利率平滑的
  forward-looking policy gap、活动综合分数、GDP-GDI discrepancy 诊断、
  reduced-form NKPC proxy decomposition 与参数估计、时变 r-star policy gap、
  金融条件领先信号、RANK/HANK 传导渠道诊断、带 Newey-West/HAC 推断的
  local-projection design、LP-IV / external-instrument local projections 及
  first-stage 诊断、compact structural New Keynesian DSGE solver、rolling
  TVP-SVAR-SV 系数和波动率诊断、支持 classical 与 HAC covariance 对照的 OLS、
  Durbin-Watson 残差自相关诊断、可选 statsmodels ADF 平稳性检验、U-MIDAS
  bridge 估计、双向固定效应与聚类标准误、hawkish/dovish policy-language
  index、文本-市场预期差、图表、manifest 和 tool trace。
- Scaffolded methods：GDPNow-style bridge logic、FAVAR、large Bayesian VAR、
  proxy SVAR、中央银行文本 embeddings、机器学习预测、causal ML 和 synthetic
  control。
- Reference methods：完整 HANK solver、sequence-space Jacobian、full-scale
  generalized-Schur 或 estimated DSGE systems、
  Distributional National Accounts、agent-based macro 和 climate macro-financial
  scenarios。
- 因果或结构性结论需要相应识别设计：外生冲击、有效工具变量、准实验 donor
  pool、结构限制，或经过校准和估计的模型 blocks。

### 常用 MCP 工具

- `list_data_sources`
- `fred_search_series`
- `fred_get_series`
- `fred_get_vintage_series`
- `bls_get_series`
- `bea_get_dataset_list`
- `bea_get_parameter_values`
- `bea_get_data`
- `search_fed_communications`
- `retrieve_fed_document`
- `compare_policy_language`
- `hawkish_dovish_index`
- `finbert_policy_sentiment`
- `textual_policy_surprise`
- `list_research_methods`
- `econometrics_engine_status`
- `sahm_rule_indicator`
- `composite_activity_score`
- `dynamic_factor_nowcast`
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
- `compute_yoy`
- `compute_mom_annualized`
- `merge_series`
- `run_ols`
- `run_panel_fe_ols`
- `make_line_chart`
- `save_research_artifact`
- `verify_research_run`

### 评估

运行 artifact 评估：

```powershell
python evals\run_eval.py
```

生成 Markdown 评估报告：

```powershell
python evals\generate_eval_report.py
```

运行方法选择评估：

```powershell
python evals\run_method_selection_eval.py
```

运行 planner task taxonomy 评估：

```powershell
python evals\run_planner_eval.py
```

检查静态 demo JavaScript：

```powershell
node scripts\check_demo_js.cjs
```

### 数据来源

实时数据工具围绕官方公共 API 设计：

- FRED 和 ALFRED，通过 St. Louis Fed API
- BEA API
- BLS API
- Federal Reserve Board RSS feeds 和官方 HTML 页面

[返回语言切换](#macro-ai-lab)
