from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import json
import math

import streamlit as st

from app.run_macro_agent import CASES, DEFAULT_QUESTION, run
from econ_mcp_server.models import structural_nk_dsge_solver
from econ_mcp_server.provenance import verify_run_manifest
from evals.run_eval import evaluate_case, read_cases

DETAILED_BRIEFS = {
    "inflation_disinflation_2022": """Research objective: Assess the main drivers of U.S. disinflation since 2022 and distinguish goods disinflation, shelter lags, and labor-market cooling.

Scope and sample: Use U.S. CPI components and labor-market context from 2021 onward. Treat latest data as the baseline, and explicitly note where vintage data would matter for a real-time policy interpretation.

Method execution details:
1. Select CPIAUCSL, CPILFESL, CUSR0000SAH1, and CUSR0000SACL1E as the inflation accounting block; use UNRATE and CES0500000003 as labor-market context; add MICH and GSCPI to discipline expectations and supply-shock interpretation.
2. Convert price indexes into year-over-year inflation rates. If possible, also compute monthly annualized inflation to detect turning points that year-over-year rates may hide.
3. Compare timing and persistence across core goods, shelter, and core CPI. Treat the earliest sustained decline as an accounting contribution, not as causal identification.
4. Run both the fixed-weight NKPC pressure decomposition and the estimated reduced-form NKPC: actual core inflation is the dependent variable, while MICH expected inflation, unemployment-gap slack, and GSCPI supply pressure enter as regressors.
5. Report beta, kappa, theta, HAC covariance type, Durbin-Watson residual diagnostic, aligned sample size, and whether the estimated kappa suggests a flat Phillips-curve signal.
6. Read the chart and NKPC estimates jointly: goods and shelter timing describe accounting contributions, while expectations and supply pressure discipline the macro interpretation.

Robustness and limitations: Compare CPI results with PCE inflation, add market-rent indicators for shelter lags, compare MICH with SPF or market-implied expectations, test latest data against vintage data where the question is historical, and state that correlation between labor cooling and disinflation is not causality.

Report requirements: include data and sample, method/model execution, assumptions and identification limits, evidence with chart references, robustness checks, limitations, and next steps.""",
    "payroll_revisions_2023": """Research objective: Evaluate whether payroll revisions changed the interpretation of the 2023 U.S. labor-market cooling narrative.

Scope and sample: Compare latest PAYEMS with at least two vintage snapshots. Focus on what forecasters and policymakers could know at the time rather than only the final revised history.

Method execution details:
1. Retrieve latest PAYEMS and vintage PAYEMS for the chosen real-time dates, keeping realtime_start and realtime_end in the tool trace.
2. Align all series to the same monthly calendar before comparison. Do not compare endpoints if one vintage has fewer observations without stating that mismatch.
3. First compare level paths, then compare monthly changes and three-month average payroll growth. The level path shows revision scale; the growth rates show whether the cooling narrative changes.
4. Calculate endpoint differences and path differences between latest and vintage data. State whether the revision changes the level, timing, sign, or magnitude of labor-market cooling.
5. Interpret the result as a real-time information-set problem: what was knowable in 2023 versus what the revised data later showed.

Robustness and limitations: Cross-check payroll revisions with unemployment, labor-force participation, aggregate hours, and household employment. Distinguish monthly revisions from benchmark revisions, and avoid treating revised data as what policymakers knew in real time.

Report requirements: explain the revision mechanism, document vintage dates, state exactly how the narrative changes, and list robustness checks using other labor-market indicators.""",
    "fomc_inflation_language": """Research objective: Assess how FOMC inflation language changed after 2021 and whether official communication moved from transitory inflation framing toward persistent risk-management language.

Scope and sample: Use official FOMC statement samples and preserve document dates. Treat text scores as communication diagnostics rather than a complete policy stance model.

Method execution details:
1. Select a transparent dictionary of inflation, labor-market, and risk terms before scoring the documents.
2. Count selected terms at the document level and preserve document dates so language intensity can be compared over time.
3. Interpret higher scores as stronger inflation-risk language, not as a direct measure of policy restrictiveness.
4. Align the hawkish/dovish shock series with a market-implied policy-expectation proxy such as DGS2 changes on statement dates, then report the communication-minus-market gap.
5. Compare scored language against the underlying statement text to avoid over-reading isolated keywords.
6. Discuss how a production version would extend the method with embeddings, topic models, sentence classification, human-coded validation labels, and narrow-window futures or OIS surprises.

Robustness and limitations: Test alternative dictionaries, normalize by document length, separate inflation sentences from labor-market sentences, compare DGS2 with fed funds futures or OIS surprises, and avoid treating keyword counts as the FOMC reaction function.

Report requirements: cite policy documents, distinguish language intensity from policy reaction functions, discuss limitations of keyword scoring, and propose validation against human-coded labels.""",
    "recession_risk_dashboard": """Research objective: Build a recession-risk assessment that combines labor-market deterioration, yield-curve information, and real-activity indicators.

Scope and sample: Use U.S. indicators including unemployment, Treasury term spread, industrial production, and housing starts. Avoid a single binary recession call unless a formal probability model is estimated.

Method execution details:
1. Compute a Sahm-rule-style labor signal from the latest three-month unemployment average relative to its prior 12-month minimum.
2. Use the 10-year minus 2-year Treasury spread as the financial-cycle signal. Explain whether the spread is inverted, steepening, or normalizing.
3. Add NFCI as a financial-conditions leading signal. Report its level, change, z-score, and whether financial conditions are tightening before real-side deterioration.
4. Standardize real-activity indicators such as industrial production and housing starts. Combine them into an activity composite only after putting them on comparable z-score scales.
5. Interpret the dashboard jointly: recession risk is elevated when labor deterioration, yield-curve stress, tighter financial conditions, and weak real activity point in the same direction.
6. Do not translate the dashboard into a recession probability unless a probit, logit, or machine-learning probability model is explicitly estimated and validated.

Robustness and limitations: Add initial claims, real personal income, consumption, credit spreads, ANFCI or G-FCI alternatives, and vintage data. Discuss pandemic distortions, data revisions, and the difference between monitoring signals and forecasts.

Report requirements: separate monitoring signals from forecasts, explain each indicator's assumption, and propose a path toward a formal probability model.""",
    "gdp_nowcast_activity": """Research objective: Produce a nowcast-style assessment of current U.S. growth conditions using activity indicators available before final GDP releases.

Scope and sample: Combine real GDP, real GDI, industrial production, retail sales, housing starts, and labor-market indicators. State the sample period and whether the analysis uses latest or real-time release data.

Method execution details:
1. Map each indicator to a growth channel: GDP as the expenditure-side anchor, GDI as the income-side cross-check, industrial production for production, retail sales for demand, housing starts for residential investment, and unemployment as an inverted labor signal.
2. Convert indicators to comparable scales using z-scores or growth rates before aggregation. If frequencies differ, state how monthly indicators are aligned with quarterly GDP.
3. Build a lightweight dynamic-factor nowcast with a Kalman-filter update, while retaining the transparent weighted z-score composite as the component-audit fallback.
4. Compute the GDP-GDI growth discrepancy and explain whether the income side confirms or qualifies the expenditure-side signal.
5. For production use, apply release-calendar discipline: only use data that were actually released by the nowcast date.

Robustness and limitations: Add inventories, trade, durable goods, construction spending, and financial conditions. Backtest nowcast errors against realized GDP and compare against GDPNow or New York Fed Nowcast-style benchmarks.

Report requirements: report component contributions, explain score interpretation, identify missing indicators, and discuss uncertainty rather than presenting the score as an official forecast.""",
    "monetary_policy_rule_gap": """Research objective: Compare the actual federal funds rate with a Taylor-rule-style policy diagnostic and assess the sensitivity of the policy gap.

Scope and sample: Use the federal funds rate, core inflation, market-implied inflation expectations, a labor-market slack proxy, and a time-varying r-star proxy. State assumptions for the inflation target, neutral real rate, slack measure, and interest-rate smoothing.

Method execution details:
1. Use FEDFUNDS as the actual policy rate. Use core CPI as the baseline inflation input, while flagging core PCE as the preferred robustness check for Fed-focused analysis.
2. Define a Taylor-rule-style benchmark: neutral real rate plus inflation plus responses to the inflation gap and slack gap.
3. Add a forward-looking benchmark using T10YIE as expected inflation and an interest-rate smoothing term i_t = rho i_(t-1) + (1-rho) i_t_target.
4. Replace the fixed neutral real-rate assumption with HLWREALRT and compute the time-varying r-star policy gap.
5. Compute the ex-ante real-rate gap versus r-star: FEDFUNDS minus expected inflation minus r-star. Explain whether restrictiveness comes from high nominal rates, lower expected inflation, or a higher neutral-rate benchmark.
6. Compute static, smoothed, and r-star-adjusted policy gaps as actual rate minus rule-implied rate. Explain the sign: positive means the actual rate is above the diagnostic benchmark; negative means below.
7. Run sensitivity checks by varying neutral rate, inflation measure, expectation proxy, slack proxy, response coefficients, and rho values around 0.8 to 0.9.

Robustness and limitations: Compare core CPI with core PCE, unemployment gap with output gap, T10YIE with T5YIFR or MICH, HLWREALRT with alternative r-star vintages, and one rule with a grid of alternative policy rules. Do not treat the rule as a policy prescription or as the Fed's true reaction function.

Report requirements: explain assumptions, show how the gap is calculated and interpreted, and list robustness checks across rule specifications.""",
    "monetary_policy_transmission_lp": """Research objective: Design a local-projection study of U.S. monetary-policy transmission from policy-rate shocks to real activity.

Scope and sample: Use FEDFUNDS, real GDP, unemployment, credit spreads, and bank lending as a compact proof-of-concept sample. Treat the raw policy-rate change as a transparent shock proxy, not as an externally identified monetary-policy shock.

Method execution details:
1. Convert real GDP to annualized quarter-over-quarter growth.
2. Define the policy shock proxy as the quarterly change in the effective federal funds rate.
3. Align the outcome, shock, lagged output-growth control, and unemployment-rate control on common quarterly dates.
4. Estimate horizon-specific local projections: y_(t+h) = alpha_h + beta_h shock_t + gamma_h controls_t + epsilon_(t+h).
5. Interpret beta_h as an impulse-response-style coefficient only under strong shock-identification assumptions.
6. Add BAA10Y and TOTLL channel diagnostics to distinguish RANK-style intertemporal substitution from financial-accelerator and liquidity-constrained household channels.
7. Report the aligned dates, controls, sample size, coefficient path, R-squared by horizon, HAC inference, Durbin-Watson residual diagnostics, and ADF stationarity checks where available.

Identification requirements: Causal monetary-transmission interpretation would require high-frequency monetary surprises, narrative shocks, external instruments, or residualized shocks from a policy reaction function. The demo should explicitly label the current estimate as a diagnostic association.

Robustness and limitations: Add inflation and broader financial-condition controls, compare with a VAR, use vintage data, test Newey-West lag sensitivity, add block-bootstrap bands, and add household balance-sheet proxies for a richer HANK interpretation.

Report requirements: include the local-projection equation, estimand, identification assumptions, model diagnostics, robustness checks, and clear caveats about small-sample inference.""",
}


def _vega_line_chart(values: list[dict[str, object]], title: str) -> None:
    st.vega_lite_chart(
        {
            "data": {"values": values},
            "mark": {"type": "line", "point": True},
            "encoding": {
                "x": {"field": "horizon", "type": "quantitative"},
                "y": {"field": "value", "type": "quantitative"},
                "color": {"field": "series", "type": "nominal"},
            },
            "title": title,
        },
        use_container_width=True,
    )


def _render_qz_plane(qz_diagnostics: dict[str, object]) -> None:
    roots = qz_diagnostics.get("generalized_eigenvalues") or []
    finite_roots = [
        {
            "real": row.get("real"),
            "imag": row.get("imag") or 0.0,
            "classification": row.get("classification"),
            "modulus": row.get("modulus"),
        }
        for row in roots
        if isinstance(row, dict) and row.get("real") is not None
    ]
    circle = [
        {"real": math.cos(2.0 * math.pi * index / 96), "imag": math.sin(2.0 * math.pi * index / 96)}
        for index in range(97)
    ]
    st.vega_lite_chart(
        {
            "layer": [
                {
                    "data": {"values": circle},
                    "mark": {"type": "line", "color": "#777", "strokeDash": [4, 4]},
                    "encoding": {
                        "x": {"field": "real", "type": "quantitative", "scale": {"domain": [-1.6, 1.6]}},
                        "y": {"field": "imag", "type": "quantitative", "scale": {"domain": [-1.6, 1.6]}},
                    },
                },
                {
                    "data": {"values": finite_roots},
                    "mark": {"type": "point", "filled": True, "size": 120},
                    "encoding": {
                        "x": {"field": "real", "type": "quantitative"},
                        "y": {"field": "imag", "type": "quantitative"},
                        "color": {"field": "classification", "type": "nominal"},
                        "tooltip": [
                            {"field": "classification", "type": "nominal"},
                            {"field": "modulus", "type": "quantitative"},
                        ],
                    },
                },
            ],
            "title": "QZ Generalized Eigenvalues",
        },
        use_container_width=True,
    )


def _render_joint_band_chart(joint_bands: dict[str, object]) -> None:
    rows = joint_bands.get("bands") or []
    if not rows:
        st.info("No joint LP-IV band was estimated for this run.")
        return
    st.vega_lite_chart(
        {
            "layer": [
                {
                    "data": {"values": rows},
                    "mark": {"type": "area", "opacity": 0.18, "color": "#4C78A8"},
                    "encoding": {
                        "x": {"field": "horizon", "type": "quantitative"},
                        "y": {"field": "joint_lower", "type": "quantitative"},
                        "y2": {"field": "joint_upper"},
                    },
                },
                {
                    "data": {"values": rows},
                    "mark": {"type": "line", "point": True, "color": "#1F4E79"},
                    "encoding": {
                        "x": {"field": "horizon", "type": "quantitative"},
                        "y": {"field": "beta_iv", "type": "quantitative"},
                        "tooltip": [
                            {"field": "horizon", "type": "quantitative"},
                            {"field": "beta_iv", "type": "quantitative"},
                            {"field": "joint_lower", "type": "quantitative"},
                            {"field": "joint_upper", "type": "quantitative"},
                        ],
                    },
                },
            ],
            "title": "LP-IV Sup-Norm Joint Confidence Band",
        },
        use_container_width=True,
    )


def _render_transmission_diagnostics(manifest: dict[str, object]) -> None:
    local_projection = manifest.get("extra", {}).get("local_projection", {})
    if not isinstance(local_projection, dict):
        return
    dsge = local_projection.get("structural_nk_dsge_solver", {})
    if isinstance(dsge, dict) and dsge.get("irf"):
        irf_rows = []
        for row in dsge["irf"]:
            irf_rows.extend(
                [
                    {"horizon": row["horizon"], "series": "output_gap", "value": row["output_gap"]},
                    {"horizon": row["horizon"], "series": "inflation", "value": row["inflation"]},
                    {"horizon": row["horizon"], "series": "nominal_rate", "value": row["nominal_rate"]},
                ]
            )
        _vega_line_chart(irf_rows, "Structural NK-DSGE IRF")
        _render_qz_plane(dsge.get("qz_diagnostics", {}))
    joint_bands = local_projection.get("joint_confidence_bands", {})
    if isinstance(joint_bands, dict):
        _render_joint_band_chart(joint_bands)


st.set_page_config(page_title="Macro AI Lab", layout="wide")

st.title("Macro AI Lab")
st.caption("AI-assisted macroeconomic research workflow using MCP tools and a Codex Skill.")

with st.sidebar:
    st.header("Run Configuration")
    case_id = st.selectbox("Workflow case", options=list(CASES), index=0)
    mode = st.radio("Data mode", options=["offline", "live"], horizontal=True)
    strict_live = st.checkbox(
        "Strict live retrieval",
        value=False,
        disabled=mode != "live",
        help="Fail live runs instead of falling back to offline sample data.",
    )
    output_dir = st.text_input("Output directory", value="outputs")
    run_eval = st.checkbox("Run evaluation after workflow", value=True)
    workflow_options = {}
    if case_id == "monetary_policy_transmission_lp":
        st.header("Transmission Panel")
        dsge_beta = st.slider("Discount factor beta", min_value=0.90, max_value=1.05, value=0.99, step=0.01)
        dsge_sigma = st.slider("Intertemporal elasticity sigma", min_value=0.50, max_value=3.00, value=1.00, step=0.10)
        dsge_kappa = st.slider("NKPC slope kappa", min_value=0.02, max_value=0.50, value=0.10, step=0.01)
        dsge_phi_pi = st.slider("Taylor inflation weight phi_pi", min_value=0.50, max_value=3.00, value=1.50, step=0.10)
        dsge_phi_x = st.slider("Taylor output-gap weight phi_x", min_value=0.00, max_value=1.50, value=0.50, step=0.05)
        dsge_rho_i = st.slider("Policy persistence rho_i", min_value=0.00, max_value=0.95, value=0.75, step=0.05)
        dsge_horizons = st.slider("DSGE horizons", min_value=4, max_value=24, value=8, step=1)
        bootstrap_replications = st.slider("Bootstrap replications", min_value=0, max_value=500, value=100, step=25)
        bootstrap_block_length = st.number_input("Bootstrap block length", min_value=1, max_value=12, value=3, step=1)
        workflow_options = {
            "dsge": {
                "beta": dsge_beta,
                "sigma": dsge_sigma,
                "kappa": dsge_kappa,
                "phi_pi": dsge_phi_pi,
                "phi_x": dsge_phi_x,
                "rho_i": dsge_rho_i,
                "horizons": dsge_horizons,
            },
            "bootstrap": {
                "replications": bootstrap_replications,
                "block_length": bootstrap_block_length,
            },
        }
        preview = structural_nk_dsge_solver(**workflow_options["dsge"])
        st.metric("BK QZ", preview["qz_diagnostics"].get("status", "n/a"))

question = st.text_area(
    "Research brief",
    value=DETAILED_BRIEFS.get(case_id, CASES.get(case_id, DEFAULT_QUESTION)),
    height=420,
    key=f"research_brief_{case_id}",
)

st.info(
    "The workflow preserves the full research brief, selects a case-specific macro method, "
    "runs deterministic tools, and saves a report, chart, manifest, and tool trace."
)

if st.button("Run workflow", type="primary"):
    result = run(
        question=question,
        output_dir=Path(output_dir),
        live=mode == "live",
        start="2021-01-01",
        end="2025-12-31",
        case_id=case_id,
        strict_live=strict_live,
        workflow_options=workflow_options,
    )
    st.success(f"Workflow complete: {result['mode']}")

    memo_path = Path(result["memo"])
    chart_path = Path(result["chart"])
    trace_path = Path(result["trace"])
    manifest_path = Path(result["manifest"])
    run_manifest_path = Path(result["run_manifest"])
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    trace = json.loads(trace_path.read_text(encoding="utf-8"))
    run_manifest = json.loads(run_manifest_path.read_text(encoding="utf-8"))
    plan = trace[0].get("plan", {}) if trace else {}

    st.subheader("Agent Decision")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Case", result["case_id"])
    col2.metric("Topic", plan.get("topic", "n/a"))
    col3.metric("Series", len(manifest.get("series", {})))
    col4.metric("Tool calls", len(trace))

    with st.expander("Planning trace", expanded=True):
        st.json(plan)

    memo_tab, chart_tab, manifest_tab, trace_tab, provenance_tab, eval_tab = st.tabs(
        ["Research Report", "Chart", "Manifest", "Tool Trace", "Run Provenance", "Eval"]
    )
    with memo_tab:
        memo_text = memo_path.read_text(encoding="utf-8")
        st.download_button("Download report", memo_text, file_name=memo_path.name)
        st.markdown(memo_text)
    with chart_tab:
        st.image(str(chart_path))
        st.download_button(
            "Download chart SVG",
            chart_path.read_text(encoding="utf-8"),
            file_name=chart_path.name,
            mime="image/svg+xml",
        )
        if result["case_id"] == "monetary_policy_transmission_lp":
            _render_transmission_diagnostics(manifest)
    with manifest_tab:
        st.download_button(
            "Download manifest",
            manifest_path.read_text(encoding="utf-8"),
            file_name=manifest_path.name,
            mime="application/json",
        )
        st.json(manifest)
    with trace_tab:
        st.download_button(
            "Download tool trace",
            trace_path.read_text(encoding="utf-8"),
            file_name=trace_path.name,
            mime="application/json",
        )
        st.json(trace)
    with provenance_tab:
        verification = verify_run_manifest(run_manifest_path)
        if verification["ok"]:
            st.success(
                f"Integrity verified: {verification['checked_artifacts']} artifacts, "
                f"run {verification['run_id']}"
            )
        else:
            st.error("Integrity verification failed")
            st.json(verification["errors"])
        st.download_button(
            "Download run manifest",
            run_manifest_path.read_text(encoding="utf-8"),
            file_name=run_manifest_path.name,
            mime="application/json",
        )
        st.json(run_manifest)
    with eval_tab:
        if run_eval:
            cases = {case["id"]: case for case in read_cases(Path("evals/macro_questions.jsonl"))}
            eval_result = evaluate_case(cases[result["case_id"]], Path(output_dir))
            passed = sum(1 for check in eval_result["checks"] if check["passed"])
            st.metric("Eval checks passed", f"{passed} / {len(eval_result['checks'])}")
            st.json(eval_result)
        else:
            st.info("Evaluation was skipped.")
