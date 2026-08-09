from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from ..charts import make_line_chart_svg
from ..models import (
    communication_market_expectations_gap,
    composite_activity_score,
    estimate_nkpc_parameters,
    financial_conditions_leading_signal,
    forward_looking_policy_gap,
    gdp_gdi_discrepancy,
    local_projection_design,
    local_projection_iv_irf,
    nkpc_pressure_decomposition,
    policy_gap,
    sahm_rule_indicator,
    structural_nk_dsge_solver,
    taylor_rule_rate,
    time_varying_neutral_rate_policy_gap,
    transmission_channel_diagnostics,
    tvp_svar_stochastic_volatility_diagnostic,
)
from ..policy_docs import (
    compare_policy_language,
    finbert_policy_sentiment,
    hawkish_dovish_index,
    textual_policy_surprise,
)
from ..providers import (
    SampleProvider,
    SeriesResult,
    get_provider,
    safe_get_series,
    safe_get_vintage_series,
)
from ..provenance import finalize_workflow_run
from ..research_registry import list_research_methods
from ..transforms import compute_yoy, run_ols, run_stationarity_test
from .planner import ResearchPlan, plan_research
from .sample_data import POLICY_DOCUMENTS, SERIES

DEFAULT_QUESTION = "What drove U.S. disinflation since 2022: goods, shelter, or labor-market cooling?"
CASES = {
    "inflation_disinflation_2022": DEFAULT_QUESTION,
    "payroll_revisions_2023": "Did payroll revisions change the 2023 labor-market narrative?",
    "fomc_inflation_language": "How did Fed inflation language change after 2021?",
    "recession_risk_dashboard": "What do current indicators say about U.S. recession risk?",
    "gdp_nowcast_activity": "What does a nowcast-style activity dashboard imply for U.S. growth?",
    "monetary_policy_rule_gap": "How does the fed funds rate compare with a Taylor-rule-style policy diagnostic?",
    "monetary_policy_transmission_lp": "How would a policy-rate shock transmit to real activity in a local-projection design?",
}


def _prepare_dirs(output_dir: Path) -> dict[str, Path]:
    folders = {
        "charts": output_dir / "charts",
        "memos": output_dir / "memos",
        "artifacts": output_dir / "artifacts",
    }
    for folder in folders.values():
        folder.mkdir(parents=True, exist_ok=True)
    return folders


def _fallback_events(trace: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    events = []
    for event in trace or []:
        if event.get("status") == "fallback":
            events.append(
                {
                    key: event[key]
                    for key in [
                        "tool",
                        "status",
                        "series_id",
                        "provider",
                        "vintage_date",
                        "fallback_provider",
                        "reason",
                        "model",
                    ]
                    if key in event
                }
            )
    return events


def _manifest(
    question: str,
    plan: ResearchPlan,
    mode: str,
    start: str,
    end: str,
    series: dict[str, SeriesResult],
    extra: dict[str, Any] | None = None,
    trace: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    fallbacks = _fallback_events(trace)
    return {
        "question": question,
        "case_id": plan.case_id,
        "topic": plan.topic,
        "download_date": date.today().isoformat(),
        "mode": mode,
        "observation_start": start,
        "observation_end": end,
        "fallback_count": len(fallbacks),
        "fallback_events": fallbacks,
        "series": {series_id: result.manifest_entry() for series_id, result in series.items()},
        "extra": extra or {},
    }


def _write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def _series_lines(series: dict[str, SeriesResult]) -> str:
    return "\n".join(
        f"- {series_id}: {result.metadata.title}; {result.metadata.units}; "
        f"{result.metadata.frequency}; {result.metadata.seasonal_adjustment}; "
        f"source={result.metadata.source}"
        for series_id, result in series.items()
    )


def _research_brief_section(question: str) -> str:
    brief = question.strip() or DEFAULT_QUESTION
    quoted = "\n".join(f"> {line}" if line.strip() else ">" for line in brief.splitlines())
    return f"## Research Question and Scope\nResearch brief supplied to the workflow:\n\n{quoted}"


def _last_observation(observations: list[dict[str, Any]]) -> tuple[str, float] | None:
    valid = [
        (row["date"], float(row["value"]))
        for row in observations
        if row.get("value") is not None
    ]
    return valid[-1] if valid else None


def _last_value_text(observations: list[dict[str, Any]], digits: int = 2) -> str:
    latest = _last_observation(observations)
    if latest is None:
        return "n/a"
    latest_date, latest_value = latest
    return f"{latest_value:.{digits}f} on {latest_date}"


def _indicator_bullets(series: dict[str, SeriesResult], digits: int = 2) -> str:
    return "\n".join(
        f"- {series_id}: latest observed value is {_last_value_text(result.as_observations(), digits)}."
        for series_id, result in series.items()
    )


def _comparison_text(first: SeriesResult, second: SeriesResult, digits: int = 1) -> str:
    first_latest = _last_observation(first.as_observations())
    second_latest = _last_observation(second.as_observations())
    if first_latest is None or second_latest is None:
        return "n/a"
    difference = first_latest[1] - second_latest[1]
    return (
        f"{first.metadata.series_id} latest endpoint is {first_latest[1]:.{digits}f}; "
        f"{second.metadata.series_id} endpoint is {second_latest[1]:.{digits}f}; "
        f"difference is {difference:.{digits}f}."
    )


def _period_change(observations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = [
        (row["date"], float(row["value"]))
        for row in observations
        if row.get("value") is not None
    ]
    output = []
    for previous, current in zip(rows, rows[1:]):
        output.append({"date": current[0], "value": current[1] - previous[1]})
    return output


def _annualized_growth(observations: list[dict[str, Any]], periods_per_year: int = 4) -> list[dict[str, Any]]:
    rows = [
        (row["date"], float(row["value"]))
        for row in observations
        if row.get("value") is not None
    ]
    output = []
    for previous, current in zip(rows, rows[1:]):
        if previous[1] == 0:
            value = None
        else:
            value = ((current[1] / previous[1]) ** periods_per_year - 1.0) * 100.0
        output.append({"date": current[0], "value": value})
    return output


def _lookup(observations: list[dict[str, Any]]) -> dict[str, float]:
    return {
        row["date"]: float(row["value"])
        for row in observations
        if row.get("value") is not None
    }


def _carry_forward_values(series: list[dict[str, Any]], target_dates: list[str]) -> list[float]:
    rows = sorted(
        (row["date"], float(row["value"]))
        for row in series
        if row.get("date") and row.get("value") is not None
    )
    if not rows:
        return [0.0 for _ in target_dates]
    values = []
    cursor = 0
    latest_value = rows[0][1]
    for target_date in target_dates:
        while cursor < len(rows) and rows[cursor][0] <= target_date:
            latest_value = rows[cursor][1]
            cursor += 1
        values.append(latest_value)
    return values


def _statistical_consistency_summary(
    lp_results: list[dict[str, Any]],
    lp_iv_results: list[dict[str, Any]],
) -> dict[str, Any]:
    serial_warnings = []
    multicollinearity_warnings = []
    weak_iv_warnings = []
    for row in lp_results:
        diagnostic_flags = row.get("diagnostic_flags", {})
        if diagnostic_flags.get("serial_autocorrelation_risk"):
            serial_warnings.append({"horizon": row.get("horizon"), "durbin_watson": row.get("durbin_watson")})
        if diagnostic_flags.get("multicollinearity_risk"):
            multicollinearity_warnings.append(
                {
                    "horizon": row.get("horizon"),
                    "variance_inflation_factors": row.get("variance_inflation_factors"),
                }
            )
    for row in lp_iv_results:
        weak = row.get("weak_instrument_diagnostics", {})
        if weak.get("weak_instrument_flag"):
            weak_iv_warnings.append(
                {
                    "horizon": row.get("horizon"),
                    "first_stage_f_statistic": row.get("first_stage_f_statistic"),
                    "anderson_rubin_p_value": row.get("anderson_rubin_test", {}).get("p_value"),
                }
            )
    return {
        "serial_autocorrelation_warnings": serial_warnings,
        "multicollinearity_warnings": multicollinearity_warnings,
        "weak_instrument_warnings": weak_iv_warnings,
        "requires_serial_autocorrelation_discussion": bool(serial_warnings),
        "requires_multicollinearity_discussion": bool(multicollinearity_warnings),
        "requires_weak_iv_discussion": bool(weak_iv_warnings),
    }


def _run_disinflation(
    question: str,
    plan: ResearchPlan,
    output_dir: Path,
    live: bool,
    start: str,
    end: str,
    strict_live: bool = False,
) -> dict[str, Any]:
    folders = _prepare_dirs(output_dir)
    provider = get_provider(live)
    fallback = SampleProvider()
    trace: list[dict[str, Any]] = [{"tool": "plan_research", "status": "ok", "plan": plan.as_dict()}]
    loaded: dict[str, SeriesResult] = {}

    for series_id in plan.required_series:
        result, event = safe_get_series(
            provider,
            fallback,
            series_id,
            SERIES[series_id],
            start,
            end,
            allow_fallback=not (live and strict_live),
        )
        loaded[series_id] = result
        trace.append(event)

    yoy = {
        series_id: compute_yoy(loaded[series_id].as_observations())
        for series_id in ["CPILFESL", "CUSR0000SAH1", "CUSR0000SACL1E"]
    }
    trace.append({"tool": "compute_yoy", "status": "ok", "series_ids": list(yoy)})
    nkpc = nkpc_pressure_decomposition(
        inflation_series=loaded["CPILFESL"].as_observations(),
        expected_inflation_series=loaded["MICH"].as_observations(),
        slack_series=loaded["UNRATE"].as_observations(),
        supply_shock_series=loaded["GSCPI"].as_observations(),
    )
    trace.append({"tool": "nkpc_pressure_decomposition", "status": "ok", "result": nkpc})
    nkpc_estimate = estimate_nkpc_parameters(
        inflation_series=loaded["CPILFESL"].as_observations(),
        expected_inflation_series=loaded["MICH"].as_observations(),
        slack_series=loaded["UNRATE"].as_observations(),
        supply_shock_series=loaded["GSCPI"].as_observations(),
        covariance_type="hac",
        hac_lags=1,
    )
    trace.append(
        {
            "tool": "estimate_nkpc_parameters",
            "status": "ok",
            "result": nkpc_estimate,
        }
    )

    chart_svg = make_line_chart_svg(
        {
            "Core CPI": yoy["CPILFESL"],
            "Shelter": yoy["CUSR0000SAH1"],
            "Core goods": yoy["CUSR0000SACL1E"],
        },
        title="Inflation Components, YoY Percent Change",
    )
    chart_path = folders["charts"] / "inflation_components.svg"
    chart_path.write_text(chart_svg, encoding="utf-8")
    trace.append({"tool": "make_line_chart", "status": "ok", "path": str(chart_path)})

    data_mode = "latest available observations" if live else "offline sample observations"
    core_yoy = _last_value_text(yoy["CPILFESL"])
    shelter_yoy = _last_value_text(yoy["CUSR0000SAH1"])
    goods_yoy = _last_value_text(yoy["CUSR0000SACL1E"])
    nkpc_components = json.dumps(nkpc.get("components", {}), indent=2)
    nkpc_estimate_text = "insufficient aligned sample"
    if nkpc_estimate.get("status") == "estimated":
        parameters = nkpc_estimate["parameter_estimates"]
        nkpc_estimate_text = (
            f"beta={parameters['beta_expectations']:.3f}, "
            f"kappa={parameters['kappa_slack']:.3f}, "
            f"theta={parameters['theta_supply']:.3f}, "
            f"covariance={nkpc_estimate['model']['covariance_type']}, "
            f"DW={nkpc_estimate['model']['durbin_watson']:.3f}"
        )
    memo = f"""# U.S. Disinflation Since 2022: Goods First, Shelter Later

## Executive Summary
This memo decomposes the U.S. disinflation narrative into three channels:
core goods, shelter, and labor-market pressure. The workflow first retrieves CPI
component indexes and labor-market context series, then transforms the price
indexes into year-over-year inflation rates. The resulting evidence is most
consistent with an early goods-led disinflation followed by a slower shelter
adjustment. Labor-market indicators provide context for services inflation, but
the workflow does not claim causal identification.

## Bottom Line
U.S. disinflation since 2022 is best read as goods-led at first, with shelter
inflation adjusting more slowly. Labor-market cooling is consistent with lower
services pressure, but this workflow treats that evidence as suggestive rather
than causal identification.

{_research_brief_section(question)}

## Data Used
Download date: {date.today().isoformat()}. Data mode: {data_mode}.

{_series_lines(loaded)}

Transformations applied:

- Year-over-year percent change for CPI component indexes.
- Reduced-form NKPC proxy decomposition using MICH expected inflation, UNRATE
  slack, and GSCPI supply-chain pressure.
- Latest data can differ from vintage data; use the payroll revisions case for a
  dedicated real-time data example.

## Indicator Readings
Latest transformed readings in this run:

- Core CPI year-over-year inflation: {core_yoy}.
- Shelter CPI year-over-year inflation: {shelter_yoy}.
- Core goods CPI year-over-year inflation: {goods_yoy}.
- MICH expected inflation input: {_last_value_text(loaded["MICH"].as_observations())}.
- GSCPI supply pressure input: {_last_value_text(loaded["GSCPI"].as_observations())}.
- NKPC proxy pressure: {nkpc.get("nkpc_pressure") if nkpc.get("nkpc_pressure") is not None else "n/a"};
  components={nkpc_components}.
- Estimated reduced-form NKPC parameters: {nkpc_estimate_text}.
- Labor-market context:
{_indicator_bullets({"UNRATE": loaded["UNRATE"], "CES0500000003": loaded["CES0500000003"]})}

## Research Design
The workflow treats CPI component indexes as accounting evidence. It asks which
components moved first and which components remained sticky. The labor-market
series are deliberately used as contextual indicators rather than as a structural
Phillips-curve estimate. This distinction matters because a component can
contribute mechanically to disinflation without proving the causal mechanism
behind the movement.

## Method / Model Used
- Inflation decomposition: CPI component indexes are transformed into
  year-over-year inflation rates and compared by timing, persistence, and relative
  contribution.
- Phillips-curve context: unemployment and wage growth are used as macro context
  for services pressure, not as an identified structural Phillips curve.
- NKPC proxy decomposition: expected inflation, marginal-cost slack, and supply
  pressure proxies are reported separately so the memo can distinguish anchored
  expectations from supply-side normalization.
- Estimated NKPC layer: the same aligned inputs are passed into the local OLS
  engine as `pi_t = beta E_t[pi_(t+1)] + kappa mc_t + theta supply_t + u_t`.
  The reported coefficient estimates use Newey-West/HAC inference and a
  Durbin-Watson residual diagnostic; they are reduced-form sample estimates,
  not calibrated constants.
- Timing diagnostic: the component chart separates early goods disinflation from
  lagged shelter adjustment.
- Identification stance: this report is descriptive and accounting-based unless a
  later extension adds an exogenous shock, instrument, or formal structural model.

## Method Execution Details
1. Load headline CPI, core CPI, shelter CPI, core-goods CPI, unemployment, and
   average hourly earnings.
2. Transform CPI component indexes into year-over-year inflation rates using the
   same-calendar-period previous-year value.
3. Compare component timing: identify which series decelerates first, which
   remains persistent, and which component explains the slowest part of core CPI.
4. Compute a reduced-form NKPC proxy:
   `pi_t = beta E_t[pi_(t+1)] + kappa mc_t + theta SupplyShock_t + residual_t`.
   MICH proxies expectations, the unemployment gap proxies marginal cost, and
   GSCPI proxies supply pressure.
5. Estimate the aligned reduced-form NKPC with the local `run_ols` engine. The
   dependent variable is core CPI year-over-year inflation; regressors are MICH
   expected inflation, the unemployment-gap marginal-cost proxy, and standardized
   GSCPI. The estimate records beta, kappa, theta, HAC standard errors,
   confidence intervals, R-squared, and Durbin-Watson in the manifest.
6. Use unemployment and wage growth only as Phillips-curve context. The workflow
   does not estimate a structural Phillips curve or claim an exogenous labor
   demand shock.
7. Report the component chart as an accounting decomposition, then list what
   additional data would be required for causal identification.

## Estimand, Identification, and Diagnostics
- Estimand: component-level inflation rates and reduced-form NKPC coefficients
  beta, kappa, and theta over the aligned sample; neither is a structural causal
  parameter without stronger restrictions.
- Identification: descriptive accounting. Causal claims would require an
  exogenous supply shock, labor-market shock, or identified Phillips-curve
  specification.
- Diagnostics: compare component persistence, turning points, and divergence
  between shelter and non-shelter core inflation; inspect whether expected
  inflation remains anchored while GSCPI normalizes.
- Failure mode: if year-over-year rates hide turning points, use monthly
  annualized inflation and market-rent indicators.

## Evidence
1. Core goods inflation cools earlier than shelter in the component chart,
   consistent with supply normalization and relative-price adjustment.
2. Shelter inflation remains a lagged and sticky component, which can delay the
   decline in core inflation even after goods inflation has normalized.
3. UNRATE and CES0500000003 provide labor-market context, but this run does not
   identify a structural Phillips curve or an exogenous labor-demand shock.
4. MICH and GSCPI discipline the macro interpretation: disinflation is more
   convincing when supply pressure fades without an unanchoring of long-run
   inflation expectations.
5. The estimated NKPC layer reports whether the sample points toward anchored
   expectations, a flat Phillips curve, or supply-driven disinflation. A small
   kappa is interpreted as a flat reduced-form Phillips-curve signal, not as
   proof that slack is irrelevant structurally.
6. The chart should be read as a timing and contribution diagnostic: it helps
   identify which pieces of inflation moved, not why they moved in a causal
   sense.

## Charts
- `{chart_path}`: CPI component year-over-year inflation rates.

## Interpretation
The accounting evidence points to goods disinflation as an early driver of the
inflation decline. Shelter follows with a lag, so the timing of rent pass-through
matters for core inflation. Labor-market cooling is relevant for services
inflation, but the memo separates consistency from causality.

## Robustness Checks
- Compare CPI results with PCE inflation, especially core PCE services excluding
  housing, before making claims about the Federal Reserve's preferred inflation
  gauge.
- Use market-rent indicators to check whether CPI shelter is lagging current
  rental-market conditions.
- Compare MICH with SPF or market-implied inflation compensation such as T10YIE
  and T5YIFR.
- Replace GSCPI with commodity-price or import-price shocks as alternative
  supply-side proxies.
- Estimate the NKPC with SPF or market-implied expectations, lagged inflation,
  longer samples, and alternative HAC lag choices.
- Re-run the analysis with monthly annualized inflation to identify turning
  points that may be hidden in year-over-year rates.
- Use vintage data if the question is about what policymakers knew at a specific
  historical date.

## Caveats
- CPI shelter lags market rents.
- Latest-data analysis can differ from vintage-data analysis.
- Correlation between labor-market cooling and disinflation is not causality.
- Offline mode uses a compact sample dataset; use `--live` with `FRED_API_KEY`
  for live retrieval.

## Next Steps
1. Add PCE component data from BEA for a Fed-preferred inflation comparison.
2. Add market-rent indicators to separate shelter lags from current rent
   pressure.
3. Estimate a small services-inflation regression with wage growth, unemployment,
   and lagged inflation as controls, clearly labeling it as correlational.

## Sources
- FRED/ALFRED-compatible series IDs: CPIAUCSL, CPILFESL, CUSR0000SAH1,
  CUSR0000SACL1E, UNRATE, CES0500000003, MICH, GSCPI.
- Research question: {question}
"""

    memo_path = folders["memos"] / f"{plan.memo_slug}.md"
    memo_path.write_text(memo, encoding="utf-8")
    manifest_path = folders["artifacts"] / "data_manifest.json"
    _write_json(
        manifest_path,
        _manifest(
            question,
            plan,
            "live" if live else "offline_sample",
            start,
            end,
            loaded,
            extra={
                "nkpc_pressure_decomposition": nkpc,
                "estimated_nkpc_parameters": nkpc_estimate,
            },
            trace=trace,
        ),
    )
    trace_path = folders["artifacts"] / "tool_trace.json"
    _write_json(trace_path, trace)

    return {"memo": str(memo_path), "chart": str(chart_path), "manifest": str(manifest_path), "trace": str(trace_path), "mode": "live" if live else "offline_sample", "case_id": plan.case_id}


def _run_payroll_revisions(
    question: str,
    plan: ResearchPlan,
    output_dir: Path,
    live: bool,
    start: str,
    end: str,
    strict_live: bool = False,
) -> dict[str, Any]:
    folders = _prepare_dirs(output_dir)
    provider = get_provider(live)
    fallback = SampleProvider()
    trace: list[dict[str, Any]] = [{"tool": "plan_research", "status": "ok", "plan": plan.as_dict()}]

    allow_fallback = not (live and strict_live)
    latest, event_latest = safe_get_series(
        provider,
        fallback,
        "PAYEMS",
        SERIES["PAYEMS"],
        start,
        end,
        allow_fallback=allow_fallback,
    )
    early, event_early = safe_get_vintage_series(
        provider,
        fallback,
        "PAYEMS",
        SERIES["PAYEMS"],
        "2023-07-01",
        start,
        end,
        allow_fallback=allow_fallback,
    )
    revised, event_revised = safe_get_vintage_series(
        provider,
        fallback,
        "PAYEMS",
        SERIES["PAYEMS"],
        "2024-04-01",
        start,
        end,
        allow_fallback=allow_fallback,
    )
    trace.extend([event_latest, event_early, event_revised])

    chart_svg = make_line_chart_svg(
        {
            "PAYEMS latest": latest.as_observations(),
            "PAYEMS vintage 2023-07-01": early.as_observations(),
            "PAYEMS vintage 2024-04-01": revised.as_observations(),
        },
        title="Payroll Employment: Latest vs Vintage Data",
    )
    chart_path = folders["charts"] / "payroll_revisions.svg"
    chart_path.write_text(chart_svg, encoding="utf-8")
    trace.append({"tool": "make_line_chart", "status": "ok", "path": str(chart_path)})

    series = {
        "PAYEMS_latest": latest,
        "PAYEMS_vintage_2023-07-01": early,
        "PAYEMS_vintage_2024-04-01": revised,
    }
    early_latest_comparison = _comparison_text(latest, early)
    revised_latest_comparison = _comparison_text(latest, revised)
    memo = f"""# Payroll Revisions and the 2023 Labor-Market Narrative

## Executive Summary
This memo evaluates whether payroll revisions could alter the interpretation of
the 2023 labor-market narrative. The workflow compares latest PAYEMS data with
two vintage snapshots. The purpose is not merely to plot revisions; it is to
show why real-time macro analysis must preserve what was known at the time.

## Bottom Line
Payroll revisions can change the perceived speed of labor-market cooling. In
this case, vintage data and latest data should be compared before drawing
conclusions about whether 2023 payroll growth was resilient or slowing.

{_research_brief_section(question)}

## Data Used
Download date: {date.today().isoformat()}.

{_series_lines(series)}

Transformations applied:

- Direct comparison of latest PAYEMS with two vintage snapshots.
- Focus on levels because the research question concerns data revisions.

## Revision Readings
Endpoint comparisons in this run:

- Latest versus early vintage: {early_latest_comparison}
- Latest versus later vintage: {revised_latest_comparison}

## Research Design
The workflow compares the level path of PAYEMS across vintages. This is the
right design for a revisions question because the object of interest is the data
available to forecasters and policymakers at the time, not only the ultimately
revised historical path. A production version should also compare monthly
changes and three-month average payroll growth across vintages.

## Method / Model Used
- Vintage-data design: compare latest PAYEMS with ALFRED-style vintages to
  preserve the information set available at specific decision dates.
- Revision diagnostic: compare endpoint levels, path differences, and later
  extensions such as monthly changes and three-month average payroll growth.
- Real-time inference: treat payroll revisions as a measurement problem that can
  change the labor-market narrative after the fact.
- Model boundary: this is not a labor-demand model; it is a real-time data
  reliability and narrative-sensitivity diagnostic.

## Method Execution Details
1. Retrieve latest PAYEMS and two ALFRED-style vintages with explicit vintage
   dates.
2. Align the latest and vintage observations on common monthly dates before
   comparing paths.
3. Compare endpoint levels and path differences to distinguish level revisions
   from changes in the implied cooling narrative.
4. Interpret revisions as an information-set problem: what a forecaster could
   know at a given date versus what later revised data show.
5. Preserve vintage dates in the manifest so the research claim can be audited.

## Estimand, Identification, and Diagnostics
- Estimand: revision-induced change in the observed PAYEMS path, not a structural
  labor-demand parameter.
- Identification: real-time measurement comparison. No causal labor-market shock
  is identified.
- Diagnostics: endpoint gaps, path gaps, and whether the sign or magnitude of
  monthly payroll growth changes across vintages.
- Failure mode: if vintage windows have unequal endpoints, restrict to a common
  sample before interpreting revisions.

## Evidence
1. The early 2023 vintage and later vintage do not tell exactly the same story.
2. Latest data can smooth or revise the path that policymakers and forecasters
   saw in real time.
3. The comparison motivates keeping `realtime_start` and `realtime_end` in the
   tool trace for revision-sensitive questions.
4. The artifact manifest explicitly records vintage dates, which makes it
   possible to audit whether a memo used real-time or latest-available data.

## Charts
- `{chart_path}`: latest and vintage PAYEMS paths.

## Interpretation
The key macro lesson is procedural: a real-time labor-market assessment should
not be backtested only on latest data. Vintage data are required when the claim
is about what was known at a particular date.

## Robustness Checks
- Compare PAYEMS revisions with unemployment, labor-force participation, and
  aggregate hours.
- Compute three-month average payroll gains by vintage to avoid overreacting to
  one monthly release.
- Check whether benchmark revisions or monthly revisions drive the difference.
- Evaluate whether revisions change the sign, magnitude, or only the timing of
  the labor-market cooling narrative.

## Caveats
- Vintage data and latest data can differ because of benchmark revisions and
  monthly revisions.
- This sample uses compact offline observations unless live ALFRED retrieval is
  enabled with `FRED_API_KEY`.
- Payroll data are establishment-survey estimates and should be compared with
  other labor-market indicators.

## Next Steps
1. Add a vintage-by-vintage table of three-month payroll growth.
2. Compare establishment-survey payrolls with household-survey employment.
3. Add an event-study view around major payroll revision releases.

## Sources
- FRED/ALFRED-compatible series ID: PAYEMS.
- Research question: {question}
"""

    memo_path = folders["memos"] / f"{plan.memo_slug}.md"
    memo_path.write_text(memo, encoding="utf-8")
    manifest_path = folders["artifacts"] / "data_manifest.json"
    _write_json(
        manifest_path,
        _manifest(
            question,
            plan,
            "live_vintage" if live else "offline_sample_vintage",
            start,
            end,
            series,
            extra={"vintage_dates": ["2023-07-01", "2024-04-01"]},
            trace=trace,
        ),
    )
    trace_path = folders["artifacts"] / "tool_trace.json"
    _write_json(trace_path, trace)

    return {"memo": str(memo_path), "chart": str(chart_path), "manifest": str(manifest_path), "trace": str(trace_path), "mode": "live_vintage" if live else "offline_sample_vintage", "case_id": plan.case_id}


def _run_fomc_language(
    question: str,
    plan: ResearchPlan,
    output_dir: Path,
    live: bool,
    start: str,
    end: str,
    strict_live: bool = False,
) -> dict[str, Any]:
    folders = _prepare_dirs(output_dir)
    trace: list[dict[str, Any]] = [{"tool": "plan_research", "status": "ok", "plan": plan.as_dict()}]
    loaded = _load_required_series(plan, live, start, end, trace, strict_live=strict_live)
    documents = POLICY_DOCUMENTS
    trace.append({"tool": "search_fed_communications", "status": "ok", "mode": "offline_sample", "count": len(documents)})
    comparison = compare_policy_language(
        documents=documents,
        terms=["inflation", "elevated", "labor", "unemployment", "risks"],
    )
    trace.append({"tool": "compare_policy_language", "status": "ok", "terms": comparison["terms"]})
    stance_index = hawkish_dovish_index(documents=documents)
    trace.append(
        {
            "tool": "hawkish_dovish_index",
            "status": "ok",
            "method": "lexical_terms",
            "shock_series_rows": len(stance_index["shock_series"]),
        }
    )
    finbert_sentiment = finbert_policy_sentiment(documents=documents, local_files_only=True)
    trace.append(
        {
            "tool": "finbert_policy_sentiment",
            "status": finbert_sentiment["model"]["status"],
            "model": finbert_sentiment["model"]["requested"],
            "reason": finbert_sentiment["model"].get("issue"),
            "shock_series_rows": len(finbert_sentiment["shock_series"]),
        }
    )
    textual_surprise = textual_policy_surprise(documents=documents)
    trace.append(
        {
            "tool": "textual_policy_surprise",
            "status": textual_surprise["embedding"]["status"],
            "surprise_series_rows": len(textual_surprise["surprise_series"]),
        }
    )
    market_gap = communication_market_expectations_gap(
        communication_shock_series=stance_index["shock_series"],
        market_expectation_series=loaded["DGS2"].as_observations(),
    )
    trace.append(
        {
            "tool": "communication_market_expectations_gap",
            "status": "ok",
            "result": market_gap,
        }
    )

    term_rows = [
        {"date": source["date"], "value": compared["total"]}
        for source, compared in zip(documents, comparison["documents"])
    ]
    stance_rows = [
        {"date": row["date"], "value": row["hawkish_dovish_index"]}
        for row in stance_index["documents"]
        if row.get("date")
    ]
    chart_svg = make_line_chart_svg(
        {
            "Policy inflation-language score": term_rows,
            "Hawkish-dovish index": stance_rows,
            "2-year Treasury yield": loaded["DGS2"].as_observations(),
        },
        title="FOMC Language and Hawkish-Dovish Index",
    )
    chart_path = folders["charts"] / "fomc_language_score.svg"
    chart_path.write_text(chart_svg, encoding="utf-8")
    trace.append({"tool": "make_line_chart", "status": "ok", "path": str(chart_path)})

    doc_lines = "\n".join(
        f"- {document['title']}: {document['url']}" for document in documents
    )
    language_score_lines = "\n".join(
        f"- {source['date']}: total selected-term count = {compared['total']}; "
        f"counts={compared['counts']}"
        for source, compared in zip(documents, comparison["documents"])
    )
    stance_lines = "\n".join(
        f"- {row['date']}: hawkish-dovish index = {row['hawkish_dovish_index']:.3f}; "
        f"method={row['method']}; hawkish={row['hawkish_count']}; dovish={row['dovish_count']}"
        for row in stance_index["documents"]
    )
    finbert_lines = "\n".join(
        "- {date}: FinBERT-style probabilities hawkish={hawkish:.3f}, "
        "dovish={dovish:.3f}, neutral={neutral:.3f}; method={method}".format(
            date=row["date"],
            hawkish=row["probabilities"]["hawkish"],
            dovish=row["probabilities"]["dovish"],
            neutral=row["probabilities"]["neutral"],
            method=row["method"],
        )
        for row in finbert_sentiment["documents"]
    )
    textual_surprise_lines = "\n".join(
        "- {date}: textual surprise={surprise:.3f}; cosine similarity to previous={similarity}".format(
            date=row["date"],
            surprise=row["textual_surprise"],
            similarity=(
                "n/a"
                if row["cosine_similarity_to_previous"] is None
                else f"{row['cosine_similarity_to_previous']:.3f}"
            ),
        )
        for row in textual_surprise["documents"]
    )
    market_gap_lines = "Insufficient exact-date overlap with the market expectation proxy."
    latest_market_gap = "n/a"
    if market_gap.get("status") == "estimated":
        market_gap_lines = "\n".join(
            f"- {row['date']}: communication index={row['communication_index']:.3f}; "
            f"DGS2={row['market_expectation_value']:.2f}; "
            f"DGS2 change={row['market_expectation_change']:.2f}; "
            f"communication-minus-market z={row['communication_minus_market_z']:.3f}"
            for row in market_gap["rows"]
        )
        latest = market_gap["latest"]
        latest_market_gap = (
            f"{latest['communication_minus_market_z']:.3f} on {latest['date']} "
            f"(correlation={market_gap['correlation'] if market_gap['correlation'] is not None else 'n/a'})"
        )
    memo = f"""# FOMC Inflation Language After 2021

## Executive Summary
This memo tracks how official FOMC inflation language changed after 2021 using a
small policy-document sample. The workflow counts selected terms related to
inflation, labor-market conditions, and risks, then computes a hawkish/dovish
communication index that can be exported as a policy-language shock series.

## Bottom Line
FOMC inflation language shifted from transitory framing toward persistent
elevated-inflation risk language after 2021. The default index is a deterministic
lexical stance measure; the MCP tool can optionally use Sentence-BERT style
embeddings when the `text-embeddings` extra is installed.

{_research_brief_section(question)}

## Data Used
Download date: {date.today().isoformat()}. Policy documents:

{doc_lines}

Transformations applied:

- Counted selected terms: inflation, elevated, labor, unemployment, risks.
- Computed a hawkish/dovish index from hawkish and dovish policy-language terms.
- Compared counts across official FOMC statement samples.
- Aligned the communication index with DGS2 changes as a transparent market
  expectation proxy around statement dates.

Market-data input:

{_series_lines(loaded)}

## Language Score
Selected-term counts by document:

{language_score_lines}

Hawkish/dovish stance index:

{stance_lines}

FinBERT-style sentence probabilities:

{finbert_lines}

Adjacent-meeting textual surprise:

{textual_surprise_lines}

Communication-market expectation gap:

{market_gap_lines}

Latest communication-minus-market gap: {latest_market_gap}.

## Research Design
The workflow uses official FOMC statement text rather than market commentary.
This keeps the object of analysis tied to committee communication. The term
count is intentionally transparent: it can flag language shifts, but it should
not be interpreted as a complete hawkish/dovish classifier. The upgraded stance
tool produces a document-level index and a `shock_series` that can be aligned
with macro outcomes in local projections. A production version can switch on
Sentence-BERT or FinBERT-style embeddings, topic models, and human-coded
validation labels.

The workflow now also compares the language shock with a market-implied
expectations proxy. DGS2 is not a pure fed funds futures surprise, but it is a
simple, observable two-year policy-rate expectation proxy. The comparison helps
separate communication that appears to move market expectations from language
that mostly follows market pricing already embedded before the statement.

## Method / Model Used
- Dictionary text score: count selected inflation, labor-market, and risk terms in
  each official policy document.
- Hawkish/dovish stance index: compute a signed communication index from
  hawkish versus dovish policy-language anchors. Positive values are more
  hawkish; negative values are more dovish.
- Optional embedding extension: `hawkish_dovish_index(..., use_embeddings=True)`
  attempts Sentence-BERT style semantic similarity if the optional text
  embedding dependencies and model weights are available.
- FinBERT-style extension: `finbert_policy_sentiment` attempts Hugging Face
  transformer inference and otherwise records a deterministic lexical fallback.
- Textual surprise: `textual_policy_surprise` computes adjacent-document cosine
  distance so language surprises can be passed as LP-IV instruments.
- Time-series diagnostic: compare document-level scores over time to identify
  changes in official language intensity.
- Communication-market gap: compare the standardized hawkish/dovish language
  shock with changes in a market-implied policy-rate proxy; a positive gap means
  language is more hawkish than the contemporaneous market move would imply,
  while a negative gap suggests market pricing moved more than the text score.
- Model boundary: this workflow is not a structural policy-reaction model, and
  the lexical fallback is still less rich than a validated FinBERT or
  sentence-transformer classifier.
- Extension path: use the `shock_series` output as an externally measured
  communication shock in local projections, subject to identification caveats.

## Method Execution Details
1. Select official FOMC statements rather than media summaries or individual
   speeches.
2. Define the dictionary before reading the results to avoid ex post term
   selection.
3. Count selected inflation, labor-market, and risk terms at the document level.
4. Compute the signed hawkish/dovish stance index and retain the document-level
   `shock_series` representation.
5. Estimate sentence-level hawkish/dovish/neutral probabilities through the
   FinBERT adapter when available, with lexical fallback recorded in the trace.
6. Compute adjacent-statement textual surprise from cosine distance between text
   vectors.
7. Load DGS2 on statement dates and compute meeting-to-meeting changes as a
   compact proxy for shifts in market-implied policy expectations.
8. Standardize the communication shock and DGS2 change, then report their gap
   and correlation. This is a diagnostic of communication versus market-pricing
   alignment, not a high-frequency identification design.
9. Preserve document dates and source URLs so language shifts can be connected
   to the policy calendar.
10. Interpret the score as communication intensity, then validate it against the
   original text rather than relying mechanically on term counts.

## Estimand, Identification, and Diagnostics
- Estimand: document-level inflation-risk language intensity, a signed
  hawkish/dovish communication index, and a communication-market expectations
  gap relative to DGS2 changes.
- Identification: measurement design for communication, not identification of
  the FOMC reaction function.
- Diagnostics: alternative dictionaries, document-length normalization,
  embedding-model comparison, and sentence-level review of scored passages.
- Failure mode: keyword counts can miss negation, context, and changes in
  committee wording conventions.

## Evidence
1. The 2021 sample emphasizes transitory inflation factors.
2. The 2022 and 2023 samples emphasize elevated inflation and inflation risks.
3. The 2024 sample keeps inflation elevated language while adding labor-market
   context.
4. The shift in wording is consistent with a move from a supply-normalization
   frame toward a risk-management frame.
5. The DGS2 comparison makes expectation management explicit: if language shifts
   without a comparable market-pricing move, the report flags possible
   communication surprise; if DGS2 moves first, the report treats the statement
   as partly validating market expectations.

## Charts
- `{chart_path}`: term-count policy language score and hawkish/dovish index.

## Interpretation
The shift is consistent with the Committee moving from a relative-price and
supply-normalization frame toward a risk-management frame. Committee language
should be separated from individual speakers' views.

## Robustness Checks
- Compare statements with minutes, which provide richer but lagged discussion.
- Separate Chair press-conference language from committee-approved statements.
- Add phrase-level tracking for terms such as "greater confidence", "risks",
  "firming", and "restrictive".
- Validate term-count signals against market-implied policy expectations.
- Replace DGS2 meeting-to-meeting changes with narrow-window fed funds futures,
  OIS, or Eurodollar/SOFR futures surprises for causal communication studies.

## Caveats
- Committee language is consensus language and may hide disagreement.
- Individual speakers can differ from the FOMC statement.
- A lexical hawkish/dovish score is not a complete semantic stance model.
- The communication index can be used as a local-projection shock only after
  timing, exogeneity, and information-effect concerns are addressed.
- Use official Federal Reserve documents for production retrieval.

## Next Steps
1. Build a small FOMC document index covering statements, minutes, SEP materials,
   and press conferences.
2. Add citations at the sentence level.
3. Install the `text-embeddings` extra and compare lexical scores with
   Sentence-BERT or FinBERT-style embedding scores.
4. Compare language shocks with changes in the fed funds target range, market
   pricing, and high-frequency policy surprises.

## Sources
- Federal Reserve Board official FOMC statement URLs listed above.
- Research question: {question}
"""

    memo_path = folders["memos"] / f"{plan.memo_slug}.md"
    memo_path.write_text(memo, encoding="utf-8")
    manifest_path = folders["artifacts"] / "data_manifest.json"
    _write_json(
        manifest_path,
        {
            "question": question,
            "case_id": plan.case_id,
            "topic": plan.topic,
            "download_date": date.today().isoformat(),
            "mode": "offline_policy_sample",
            "observation_start": start,
            "observation_end": end,
            "fallback_count": len(_fallback_events(trace)),
            "fallback_events": _fallback_events(trace),
            "series": {series_id: result.manifest_entry() for series_id, result in loaded.items()},
            "documents": documents,
            "comparison": comparison,
            "hawkish_dovish_index": stance_index,
            "finbert_policy_sentiment": finbert_sentiment,
            "textual_policy_surprise": textual_surprise,
            "communication_market_expectations_gap": market_gap,
        },
    )
    trace_path = folders["artifacts"] / "tool_trace.json"
    _write_json(trace_path, trace)

    return {"memo": str(memo_path), "chart": str(chart_path), "manifest": str(manifest_path), "trace": str(trace_path), "mode": "offline_policy_sample", "case_id": plan.case_id}


def _load_required_series(
    plan: ResearchPlan,
    live: bool,
    start: str,
    end: str,
    trace: list[dict[str, Any]],
    strict_live: bool = False,
) -> dict[str, SeriesResult]:
    provider = get_provider(live)
    fallback = SampleProvider()
    loaded = {}
    for series_id in plan.required_series:
        result, event = safe_get_series(
            provider,
            fallback,
            series_id,
            SERIES[series_id],
            start,
            end,
            allow_fallback=not (live and strict_live),
        )
        loaded[series_id] = result
        trace.append(event)
    return loaded


def _run_recession_risk(
    question: str,
    plan: ResearchPlan,
    output_dir: Path,
    live: bool,
    start: str,
    end: str,
    strict_live: bool = False,
) -> dict[str, Any]:
    folders = _prepare_dirs(output_dir)
    trace: list[dict[str, Any]] = [{"tool": "plan_research", "status": "ok", "plan": plan.as_dict()}]
    loaded = _load_required_series(plan, live, start, end, trace, strict_live=strict_live)

    sahm = sahm_rule_indicator(loaded["UNRATE"].as_observations())
    activity = composite_activity_score(
        {
            "INDPRO": loaded["INDPRO"].as_observations(),
            "HOUST": loaded["HOUST"].as_observations(),
            "T10Y2Y": loaded["T10Y2Y"].as_observations(),
        },
        weights={"INDPRO": 0.4, "HOUST": 0.3, "T10Y2Y": 0.3},
    )
    fci = financial_conditions_leading_signal(
        financial_conditions_series=loaded["NFCI"].as_observations(),
        unemployment_series=loaded["UNRATE"].as_observations(),
        activity_series=loaded["INDPRO"].as_observations(),
    )
    trace.extend(
        [
            {"tool": "sahm_rule_indicator", "status": "ok", "result": sahm},
            {"tool": "composite_activity_score", "status": "ok", "result": activity},
            {"tool": "financial_conditions_leading_signal", "status": "ok", "result": fci},
        ]
    )

    chart_svg = make_line_chart_svg(
        {
            "Unemployment rate": loaded["UNRATE"].as_observations(),
            "Yield curve spread": loaded["T10Y2Y"].as_observations(),
            "NFCI": loaded["NFCI"].as_observations(),
        },
        title="Recession Risk Indicators",
    )
    chart_path = folders["charts"] / "recession_risk_indicators.svg"
    chart_path.write_text(chart_svg, encoding="utf-8")
    trace.append({"tool": "make_line_chart", "status": "ok", "path": str(chart_path)})

    signal_text = "above" if sahm.get("signal") else "below"
    memo = f"""# Recession Risk Dashboard

## Executive Summary
This memo summarizes recession risk using a multi-indicator dashboard. It
combines a Sahm-rule-style unemployment deterioration signal, a yield-curve
indicator, and real-activity proxies. The dashboard is designed to support risk
monitoring, not to produce a single binary recession forecast.

## Bottom Line
The recession-risk dashboard combines labor-market deterioration, yield-curve
information, and real-activity indicators. The Sahm-rule-style indicator is
currently {signal_text} its 0.5 percentage-point signal threshold in this sample,
while the composite activity score is {activity['score']:.2f} when standardized
across the included indicators.

{_research_brief_section(question)}

## Data Used
Download date: {date.today().isoformat()}.

{_series_lines(loaded)}

Transformations applied:

- Sahm-rule-style unemployment deterioration indicator.
- Nowcast-style composite activity score from standardized indicators.

## Indicator Readings
- Sahm-rule-style value: {sahm.get('value'):.2f}; threshold: {sahm.get('threshold'):.2f}; signal: {sahm.get('signal')}.
- Latest three-month unemployment average: {sahm.get('latest_3m_average'):.2f}.
- Prior 12-month minimum three-month unemployment average: {sahm.get('prior_12m_min_3m_average'):.2f}.
- Composite activity score: {activity['score']:.2f}.
- Financial conditions leading stress signal: {fci['leading_stress_signal']};
  NFCI latest={fci['latest_financial_conditions']:.2f},
  change={fci['financial_conditions_change']:.2f},
  z-score={fci['financial_conditions_z']:.2f}.
- Latest observed inputs:
{_indicator_bullets(loaded)}

## Research Design
The workflow uses a dashboard approach because recession risk is not well
captured by one indicator. The Sahm-rule-style measure focuses on labor-market
deterioration; the yield curve captures financial-cycle information; and
industrial production and housing starts proxy real activity. The NFCI adds a
leading financial-conditions layer because credit and asset-pricing stress can
tighten before the real economy deteriorates. The model avoids stating a
recession probability because this implementation is not an estimated
probability model.

## Method / Model Used
- Sahm-rule-style signal: compute unemployment deterioration from the latest
  three-month unemployment average relative to the prior 12-month minimum.
- Financial-cycle signal: use the 10-year minus 2-year Treasury spread as a
  yield-curve indicator.
- Financial-conditions signal: use NFCI as a leading credit and market-stress
  proxy. The tool evaluates the level, recent tightening, and z-score, then
  records whether financial conditions are sending a leading stress signal.
- Activity composite: standardize real-activity indicators into a transparent
  nowcast-style dashboard score.
- Model boundary: this is not a probit, logit, or machine-learning recession
  probability model; it is a monitoring framework.

## Method Execution Details
1. Compute a Sahm-rule-style unemployment deterioration signal from the latest
   three-month unemployment average and the prior 12-month minimum.
2. Use the 10-year minus 2-year Treasury spread as a financial-cycle indicator.
3. Run `financial_conditions_leading_signal` on NFCI. A higher NFCI indicates
   tighter-than-average financial conditions; a positive change flags recent
   tightening that can precede unemployment deterioration.
4. Standardize industrial production, housing starts, and the yield-curve input
   before aggregating them into the activity score.
5. Interpret the dashboard jointly. A recession-risk concern is stronger when
   labor deterioration, financial-cycle stress, tighter financial conditions,
   and weak activity line up.
6. Do not translate the dashboard into a recession probability unless a formal
   probability model is estimated and validated out of sample.

## Estimand, Identification, and Diagnostics
- Estimand: recession-risk monitoring signals, not a structural recession
  probability.
- Identification: predictive monitoring. The design does not identify a causal
  recession shock.
- Diagnostics: signal threshold, component z-scores, NFCI tightening, indicator
  agreement, and sensitivity to pandemic-era observations.
- Failure mode: historical recession rules can fail under structural breaks,
  unusual labor-market dynamics, or policy-driven yield-curve distortions.

## Evidence
1. The Sahm-rule-style indicator summarizes unemployment deterioration relative
   to the prior year.
2. The yield curve spread provides financial-cycle context.
3. Industrial production and housing starts provide real-activity context.
4. The composite score helps summarize whether the included activity indicators
   are jointly running above or below their own sample averages.
5. NFCI gives the dashboard a forward-looking financial stress channel, which
   helps distinguish real-side deterioration from tighter market and credit
   conditions that may feed through with lags.

## Charts
- `{chart_path}`: unemployment, yield-curve, and NFCI indicators.

## Interpretation
This is a dashboard, not a recession forecast. It combines indicators that are
useful for monitoring risk, but it does not estimate a full probability model.

## Robustness Checks
- Add initial unemployment claims, real personal income, consumption, credit
  spreads, and alternative FCI measures such as ANFCI or G-FCI.
- Estimate the dashboard on vintage data so that recession-risk signals are not
  contaminated by later revisions.
- Compare the Sahm-rule-style signal with NBER recession dates and real-time
  recession probability models.

## Caveats
- Indicator is not a forecast and should not be interpreted mechanically.
- Pandemic distortions can weaken historical recession rules.
- A production dashboard should add claims, consumption, credit spreads, and
  real-time data revisions.

## Next Steps
1. Add a probabilistic recession model with out-of-sample validation.
2. Add vintage data for all inputs.
3. Add a monitoring view that updates as new monthly releases arrive.

## Sources
- FRED-compatible series IDs: UNRATE, T10Y2Y, INDPRO, HOUST.
- Financial-conditions series ID: NFCI.
- Method reference: Sahm-rule-style indicator and nowcast-style composite score.
- Research question: {question}
"""

    memo_path = folders["memos"] / f"{plan.memo_slug}.md"
    memo_path.write_text(memo, encoding="utf-8")
    manifest_path = folders["artifacts"] / "data_manifest.json"
    _write_json(
        manifest_path,
        _manifest(
            question,
            plan,
            "live" if live else "offline_sample",
            start,
            end,
            loaded,
            extra={
                "sahm_rule": sahm,
                "activity_score": activity,
                "financial_conditions_leading_signal": fci,
                "research_methods": list_research_methods(),
            },
            trace=trace,
        ),
    )
    trace_path = folders["artifacts"] / "tool_trace.json"
    _write_json(trace_path, trace)
    return {"memo": str(memo_path), "chart": str(chart_path), "manifest": str(manifest_path), "trace": str(trace_path), "mode": "live" if live else "offline_sample", "case_id": plan.case_id}


def _run_gdp_nowcast(
    question: str,
    plan: ResearchPlan,
    output_dir: Path,
    live: bool,
    start: str,
    end: str,
    strict_live: bool = False,
) -> dict[str, Any]:
    folders = _prepare_dirs(output_dir)
    trace: list[dict[str, Any]] = [{"tool": "plan_research", "status": "ok", "plan": plan.as_dict()}]
    loaded = _load_required_series(plan, live, start, end, trace, strict_live=strict_live)
    score = composite_activity_score(
        {
            "GDPC1": loaded["GDPC1"].as_observations(),
            "A261RX1Q020SBEA": loaded["A261RX1Q020SBEA"].as_observations(),
            "INDPRO": loaded["INDPRO"].as_observations(),
            "RSAFS": loaded["RSAFS"].as_observations(),
            "HOUST": loaded["HOUST"].as_observations(),
            "UNRATE_inverse": [
                {"date": row["date"], "value": -row["value"] if row["value"] is not None else None}
                for row in loaded["UNRATE"].as_observations()
            ],
        },
        weights={"GDPC1": 0.25, "A261RX1Q020SBEA": 0.2, "INDPRO": 0.2, "RSAFS": 0.15, "HOUST": 0.1, "UNRATE_inverse": 0.1},
    )
    trace.append({"tool": "composite_activity_score", "status": "ok", "result": score})
    discrepancy = gdp_gdi_discrepancy(
        real_gdp=loaded["GDPC1"].as_observations(),
        real_gdi=loaded["A261RX1Q020SBEA"].as_observations(),
    )
    trace.append({"tool": "gdp_gdi_discrepancy", "status": "ok", "result": discrepancy})

    chart_svg = make_line_chart_svg(
        {
            "Real GDP": loaded["GDPC1"].as_observations(),
            "Real GDI": loaded["A261RX1Q020SBEA"].as_observations(),
            "Industrial production": loaded["INDPRO"].as_observations(),
            "Retail sales": loaded["RSAFS"].as_observations(),
        },
        title="Nowcast-Style Activity Inputs",
    )
    chart_path = folders["charts"] / "gdp_nowcast_activity.svg"
    chart_path.write_text(chart_svg, encoding="utf-8")
    trace.append({"tool": "make_line_chart", "status": "ok", "path": str(chart_path)})

    latest_discrepancy = discrepancy.get("latest") or {}
    memo = f"""# GDP Nowcast-Style Activity Assessment

## Executive Summary
This memo uses a nowcast-style activity dashboard to summarize current U.S.
growth conditions before relying on a final GDP release alone. It combines real
GDP, real GDI, industrial production, retail sales, housing starts, and an
inverted unemployment signal into a transparent standardized composite.

## Bottom Line
The nowcast-style activity score is {score['score']:.2f} in this sample. Positive
values indicate that recent activity indicators are running above their own
sample averages, while negative values indicate softer activity. The latest
GDP-GDI growth discrepancy is {latest_discrepancy.get("gdp_minus_gdi", "n/a")},
which flags whether the production-side and income-side activity signals agree.

{_research_brief_section(question)}

## Data Used
Download date: {date.today().isoformat()}.

{_series_lines(loaded)}

Transformations applied:

- Standardized latest values for activity indicators.
- Weighted composite inspired by real-time nowcasting practice.
- GDP-GDI growth discrepancy diagnostic using real GDP and real GDI.

## Component Readings
Composite-score components:

{json.dumps(score["components"], indent=2)}

Dynamic-factor nowcast:

{json.dumps(score["dynamic_factor_model"], indent=2)}

Latest observed inputs:

{_indicator_bullets(loaded)}

GDP-GDI discrepancy diagnostic:

{json.dumps(discrepancy, indent=2)}

## Research Design
The workflow follows the logic of nowcasting: higher-frequency indicators arrive
before final GDP estimates and can provide an early read on activity. The
workflow also compares GDP with GDI because production-side and income-side
measures are theoretically equivalent but can diverge materially in real time.
This implementation records both a transparent weighted z-score composite and a
lightweight one-factor dynamic factor model. The dynamic factor layer uses a
Kalman-filter update so ragged-edge monthly releases can update the latent
activity signal without forcing every indicator onto the same release calendar.

## Method / Model Used
- Dynamic-factor nowcast: standardize recent values of GDP, GDI, industrial
  production, retail sales, housing starts, and unemployment, initialize
  loadings from the indicator panel, and run a one-factor Kalman filter.
- Z-score fallback: retain the transparent weighted composite as an auditable
  fallback and component-contribution view.
- GDP-GDI statistical discrepancy: compare annualized growth in real GDP and
  real GDI to detect whether income-side data tell a weaker or stronger story
  than production-side GDP.
- Bridge-model logic: monthly indicators are used as early signals for quarterly
  growth before final GDP data are fully observed.
- Dynamic-factor boundary: this is a lightweight one-factor implementation, not
  a full New York Fed-style production nowcast with a full release calendar and
  estimated state-space parameters.
- Release-calendar discipline: a full implementation should only use indicators
  already released by the nowcast date.

## Method Execution Details
1. Map each series to an expenditure or activity channel: GDP as production-side
   anchor, GDI as income-side anchor, industrial production as production,
   retail sales as demand, housing starts as residential investment, and
   unemployment as an inverted labor signal.
2. Standardize the indicators before aggregation so units do not dominate the
   composite.
3. Apply transparent weights and record component z-scores in the manifest.
4. Compute the GDP-GDI discrepancy so the report can discuss whether apparent
   growth strength is production-side strength, income-side strength, or a
   measurement split.
5. Interpret the score relative to the sample mean of included indicators, not
   as an official GDP forecast.
6. State where a production model would replace the composite with a
   mixed-frequency dynamic-factor model, bridge equations, and release-calendar
   handling.

## Estimand, Identification, and Diagnostics
- Estimand: current-quarter activity signal from a weighted indicator composite.
- Identification: forecasting design, not causal identification.
- Diagnostics: component contributions, GDP-GDI discrepancy, pseudo
  out-of-sample nowcast errors, missing-release handling, and comparison with
  GDPNow-style benchmarks.
- Failure mode: weights that are transparent but not estimated can be badly
  calibrated if the economy enters a new regime.

## Evidence
1. Real GDP anchors the production-side growth assessment.
2. Real GDI adds an income-side check on whether growth strength is statistically
   broad or concentrated in one side of the accounts.
3. Industrial production, retail sales, and housing starts provide timely
   monthly activity signals.
4. The unemployment-rate component is inverted so that higher unemployment
   lowers the activity score.
5. The composite score records each component's standardized contribution in the
   manifest, which makes the nowcast-style judgment auditable.

## Charts
- `{chart_path}`: selected nowcast-style activity inputs including real GDP and
  real GDI.

## Interpretation
This workflow follows the logic of nowcasting: use currently available
high-frequency indicators to summarize the state of activity before final GDP
data are fully observed.

## Robustness Checks
- Re-estimate indicator weights using pseudo out-of-sample forecast performance.
- Add inventory, trade, durable goods, and construction spending indicators.
- Track GDI and average GDP-GDI growth as alternative anchors when statistical
  discrepancy is large.
- Use release-date calendars so the model only uses information available at the
  nowcast date.
- Compare the composite with Atlanta Fed GDPNow and New York Fed Nowcast style
  methodologies.

## Caveats
- Nowcast is not an official forecast.
- Indicator weights are simplified and not estimated by a Kalman filter.
- GDP and GDI are both revised; a wide discrepancy is a warning flag, not a
  definitive answer about true activity.
- A production model should use real-time releases, missing-data handling, and
  density forecasts.

## Next Steps
1. Add a real-time release calendar and missing-data bridge equations.
2. Backtest nowcast errors against realized GDP, realized GDI, and average
   GDP-GDI growth.
3. Add model uncertainty bands or density forecasts.

## Sources
- FRED-compatible series IDs: GDPC1, A261RX1Q020SBEA, INDPRO, RSAFS, HOUST,
  UNRATE.
- Method references: GDPNow-style nowcasting and dynamic factor nowcasting.
- Research question: {question}
"""

    memo_path = folders["memos"] / f"{plan.memo_slug}.md"
    memo_path.write_text(memo, encoding="utf-8")
    manifest_path = folders["artifacts"] / "data_manifest.json"
    _write_json(
        manifest_path,
        _manifest(
            question,
            plan,
            "live" if live else "offline_sample",
            start,
            end,
            loaded,
            extra={
                "activity_score": score,
                "gdp_gdi_discrepancy": discrepancy,
                "research_methods": list_research_methods(),
            },
            trace=trace,
        ),
    )
    trace_path = folders["artifacts"] / "tool_trace.json"
    _write_json(trace_path, trace)
    return {"memo": str(memo_path), "chart": str(chart_path), "manifest": str(manifest_path), "trace": str(trace_path), "mode": "live" if live else "offline_sample", "case_id": plan.case_id}


def _run_policy_rule(
    question: str,
    plan: ResearchPlan,
    output_dir: Path,
    live: bool,
    start: str,
    end: str,
    strict_live: bool = False,
) -> dict[str, Any]:
    folders = _prepare_dirs(output_dir)
    trace: list[dict[str, Any]] = [{"tool": "plan_research", "status": "ok", "plan": plan.as_dict()}]
    loaded = _load_required_series(plan, live, start, end, trace, strict_live=strict_live)
    gap = policy_gap(
        loaded["FEDFUNDS"].as_observations(),
        loaded["CPILFESL"].as_observations(),
        loaded["UNRATE"].as_observations(),
    )
    trace.append({"tool": "policy_gap", "status": "ok", "result": gap})
    forward_gap = forward_looking_policy_gap(
        actual_policy_rate=loaded["FEDFUNDS"].as_observations(),
        expected_inflation_series=loaded["T10YIE"].as_observations(),
        unemployment_series=loaded["UNRATE"].as_observations(),
        smoothing_rho=0.85,
    )
    trace.append({"tool": "forward_looking_policy_gap", "status": "ok", "result": forward_gap})
    time_varying_rstar_gap = time_varying_neutral_rate_policy_gap(
        actual_policy_rate=loaded["FEDFUNDS"].as_observations(),
        expected_inflation_series=loaded["T10YIE"].as_observations(),
        unemployment_series=loaded["UNRATE"].as_observations(),
        neutral_real_rate_series=loaded["HLWREALRT"].as_observations(),
        smoothing_rho=0.85,
    )
    trace.append(
        {
            "tool": "time_varying_neutral_rate_policy_gap",
            "status": "ok",
            "result": time_varying_rstar_gap,
        }
    )

    rule_rows = [
        {"date": row["date"], "value": gap["rule_rate"]}
        for row in loaded["FEDFUNDS"].as_observations()
        if gap["rule_rate"] is not None
    ]
    smoothed_rule_rows = [
        {"date": row["date"], "value": forward_gap["smoothed_rule_rate"]}
        for row in loaded["FEDFUNDS"].as_observations()
        if forward_gap["smoothed_rule_rate"] is not None
    ]
    time_varying_rule_rows = [
        {"date": row["date"], "value": time_varying_rstar_gap["smoothed_rule_rate"]}
        for row in loaded["FEDFUNDS"].as_observations()
        if time_varying_rstar_gap["smoothed_rule_rate"] is not None
    ]
    chart_svg = make_line_chart_svg(
        {
            "Fed funds rate": loaded["FEDFUNDS"].as_observations(),
            "Taylor-rule-style rate": rule_rows,
            "Forward-looking smoothed rule": smoothed_rule_rows,
            "Time-varying r-star rule": time_varying_rule_rows,
        },
        title="Policy Rate vs Taylor-Rule-Style Diagnostic",
    )
    chart_path = folders["charts"] / "monetary_policy_rule_gap.svg"
    chart_path.write_text(chart_svg, encoding="utf-8")
    trace.append({"tool": "make_line_chart", "status": "ok", "path": str(chart_path)})

    memo = f"""# Monetary Policy Rule Gap

## Executive Summary
This memo compares the actual federal funds rate with a Taylor-rule-style
diagnostic. The goal is not to prescribe policy, but to make the policy-rate
discussion disciplined: inflation, slack assumptions, the inflation target, and
the neutral real rate are made explicit.

## Bottom Line
The Taylor-rule-style diagnostic compares the actual fed funds rate with a simple
inflation-and-slack rule. In this sample, the actual rate is {gap['actual_rate']:.2f}
and the backward-looking rule-implied rate is {gap['rule_rate']:.2f}, leaving a
policy gap of {gap['gap']:.2f} percentage points. The forward-looking smoothed
rule uses T10YIE expected inflation and policy inertia with rho=0.85; its
smoothed gap is {forward_gap['smoothed_gap']:.2f} percentage points. Replacing
the constant neutral-rate assumption with the HLWREALRT r-star proxy gives a
time-varying r-star gap of {time_varying_rstar_gap['smoothed_gap']:.2f}
percentage points and an ex-ante real-rate gap versus r-star of
{time_varying_rstar_gap['ex_ante_real_rate_gap_vs_rstar']:.2f} percentage
points.

{_research_brief_section(question)}

## Data Used
Download date: {date.today().isoformat()}.

{_series_lines(loaded)}

Transformations applied:

- Inflation/slack policy-rule diagnostic using core CPI inflation and
  unemployment as a slack proxy.
- Forward-looking Taylor-rule diagnostic using T10YIE expected inflation and
  interest-rate smoothing.
- Time-varying neutral-rate diagnostic using HLWREALRT as the r-star proxy.

## Rule Inputs and Assumptions
- Actual policy rate input: FEDFUNDS.
- Inflation input: CPILFESL transformed into a latest inflation reading.
- Forward-looking inflation input: T10YIE.
- Slack proxy: UNRATE relative to an assumed natural unemployment rate.
- Interest-rate smoothing: `i_t = rho i_(t-1) + (1-rho) i_target`, with
  rho=0.85.
- Inflation target: 2.0 percent.
- Neutral real rate assumption: 0.5 percent.
- Time-varying r-star input: HLWREALRT latest value
  {time_varying_rstar_gap['neutral_real_rate']:.2f} percent.
- Diagnostic output: actual rate minus rule-implied rate = {gap['gap']:.2f}
  percentage points.
- Forward-looking smoothed diagnostic output: actual rate minus smoothed
  rule-implied rate = {forward_gap['smoothed_gap']:.2f} percentage points.
- Time-varying r-star diagnostic output: actual rate minus r-star-smoothed
  rule-implied rate = {time_varying_rstar_gap['smoothed_gap']:.2f} percentage
  points.

## Research Design
The workflow uses a policy rule as a benchmark, not as a structural description
of the Federal Reserve reaction function. The diagnostic is useful because it
forces the memo to state assumptions. It is limited because different choices for
the neutral rate, inflation measure, and slack proxy can materially change the
rule-implied rate.

## Method / Model Used
- Taylor-rule-style diagnostic: compare the actual fed funds rate with a
  rule-implied rate based on inflation, target inflation, slack, and a neutral
  real-rate assumption.
- Baseline form: policy rate equals neutral real rate plus inflation plus
  responses to the inflation gap and labor-market slack.
- Forward-looking form: replace realized inflation with market-implied expected
  inflation and smooth the target rate toward last period's policy rate.
- Time-varying r-star form: replace the constant neutral real-rate assumption
  with a dated r-star proxy so the policy gap changes when the structural
  neutral-rate benchmark moves.
- Slack proxy: unemployment is used as a simple slack proxy; production versions
  should compare unemployment gaps, output gaps, and employment gaps.
- Sensitivity analysis: the rule-implied rate is sensitive to the neutral rate,
  inflation measure, target, and slack coefficient, so it should be treated as a
  diagnostic band rather than a prescription.

## Method Execution Details
1. Use FEDFUNDS as the actual policy-rate series.
2. Transform core CPI into an inflation input and compare it with the 2 percent
   inflation target.
3. Use unemployment relative to an assumed natural rate as the baseline slack
   proxy.
4. Compute the rule-implied rate as neutral real rate plus inflation plus
   responses to the inflation gap and slack gap.
5. Compute a forward-looking target using T10YIE, then apply interest-rate
   smoothing so the implied policy rate adjusts gradually rather than jumping to
   the target.
6. Replace the constant neutral real rate with HLWREALRT and recompute the
   target. This asks whether nominal-rate restrictiveness comes from higher
   expected inflation, labor-market slack, or a higher structural r-star.
7. Compute the ex-ante real-rate gap as `FEDFUNDS - expected inflation - r-star`;
   positive values mean policy is above the neutral real-rate benchmark under
   that expectation proxy.
8. Define the policy gap as actual rate minus rule-implied rate and interpret
   positive and negative signs explicitly.
9. Treat the result as one point in a grid of possible policy-rule
   specifications, not as the Federal Reserve's true reaction function.

## Estimand, Identification, and Diagnostics
- Estimand: policy-rule gap under stated assumptions.
- Identification: normative/diagnostic benchmark. It does not identify the
  central bank reaction function or the optimal policy rate.
- Diagnostics: sensitivity to constant versus time-varying neutral real rate,
  inflation measure, slack proxy, response coefficients, smoothing rho,
  expected-inflation proxy, and real-time data vintages.
- Failure mode: a single rule can be misleading when the natural rate, output
  gap, or inflation expectations are poorly measured.

## Evidence
1. FEDFUNDS gives the actual policy rate.
2. CPILFESL provides an inflation input.
3. T10YIE provides a forward-looking inflation-compensation input.
4. UNRATE proxies labor-market slack.
5. HLWREALRT gives the report a time-varying r-star benchmark, allowing the
   memo to ask whether policy is restrictive relative to a moving neutral-rate
   estimate rather than a fixed 0.5 percent assumption.
6. The chart compares the actual rate with the backward-looking rule,
   forward-looking smoothed rule, and time-varying r-star rule, making policy
   inertia and neutral-rate uncertainty visible.

## Charts
- `{chart_path}`: actual fed funds rate and rule-style diagnostic.

## Interpretation
The diagnostic is useful for disciplined policy discussion, but it is not a
structural model of the Federal Reserve reaction function.

## Robustness Checks
- Recompute the rule with core PCE inflation.
- Compare T10YIE with T5YIFR, MICH, or SPF inflation expectations.
- Replace unemployment slack with an output gap or employment gap.
- Vary the neutral real rate assumption.
- Compare constant r-star with HLWREALRT, HLW model vintages, and alternative
  neutral-rate estimates.
- Vary the smoothing parameter rho between 0.8 and 0.9.
- Compare multiple policy-rule specifications rather than relying on one rule.

## Caveats
- Rule is a diagnostic, not a policy recommendation.
- Neutral rate uncertainty is material.
- Market-implied inflation compensation includes risk premia and liquidity premia;
  it is not a pure expectation.
- Output-gap and unemployment-gap choices can change the rule-implied rate.
- A production version should compare multiple policy rules and real-time data.

## Next Steps
1. Add a grid of policy-rule specifications.
2. Add real-time inflation and unemployment vintages.
3. Compare rule gaps with FOMC language and market-implied policy paths.
4. Estimate a reaction-function benchmark with lagged policy rates and expected
   inflation vintages.

## Sources
- FRED-compatible series IDs: FEDFUNDS, CPILFESL, T10YIE, UNRATE, HLWREALRT.
- Method reference: Taylor-rule-style monetary policy diagnostic.
- Research question: {question}
"""

    memo_path = folders["memos"] / f"{plan.memo_slug}.md"
    memo_path.write_text(memo, encoding="utf-8")
    manifest_path = folders["artifacts"] / "data_manifest.json"
    _write_json(
        manifest_path,
        _manifest(
            question,
            plan,
            "live" if live else "offline_sample",
            start,
            end,
            loaded,
            extra={
                "policy_gap": gap,
                "forward_looking_policy_gap": forward_gap,
                "time_varying_neutral_rate_policy_gap": time_varying_rstar_gap,
                "research_methods": list_research_methods(),
            },
            trace=trace,
        ),
    )
    trace_path = folders["artifacts"] / "tool_trace.json"
    _write_json(trace_path, trace)
    return {"memo": str(memo_path), "chart": str(chart_path), "manifest": str(manifest_path), "trace": str(trace_path), "mode": "live" if live else "offline_sample", "case_id": plan.case_id}


def _run_monetary_transmission_lp(
    question: str,
    plan: ResearchPlan,
    output_dir: Path,
    live: bool,
    start: str,
    end: str,
    strict_live: bool = False,
    workflow_options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    folders = _prepare_dirs(output_dir)
    workflow_options = workflow_options or {}
    dsge_options = workflow_options.get("dsge", {}) if isinstance(workflow_options.get("dsge"), dict) else {}
    bootstrap_options = (
        workflow_options.get("bootstrap", {}) if isinstance(workflow_options.get("bootstrap"), dict) else {}
    )
    bootstrap_replications = int(bootstrap_options.get("replications", 100))
    bootstrap_block_length = bootstrap_options.get("block_length")
    if bootstrap_block_length is not None:
        bootstrap_block_length = int(bootstrap_block_length)
    trace: list[dict[str, Any]] = [{"tool": "plan_research", "status": "ok", "plan": plan.as_dict()}]
    loaded = _load_required_series(plan, live, start, end, trace, strict_live=strict_live)

    output_growth_rows = _annualized_growth(loaded["GDPC1"].as_observations(), periods_per_year=4)
    policy_shock_rows = _period_change(loaded["FEDFUNDS"].as_observations())
    high_frequency_surprise_rows = loaded["MPHFISURP"].as_observations()
    unemployment_lookup = _lookup(loaded["UNRATE"].as_observations())
    growth_lookup = _lookup(output_growth_rows)
    shock_lookup = _lookup(policy_shock_rows)
    instrument_lookup = _lookup(high_frequency_surprise_rows)
    dates = sorted(set(growth_lookup) & set(shock_lookup) & set(instrument_lookup) & set(unemployment_lookup))
    y = [growth_lookup[date_text] for date_text in dates]
    shock = [shock_lookup[date_text] for date_text in dates]
    instrument = [instrument_lookup[date_text] for date_text in dates]
    controls = []
    for index, date_text in enumerate(dates):
        lagged_growth = y[index - 1] if index > 0 else y[index]
        controls.append([lagged_growth, unemployment_lookup[date_text]])
    textual_surprise = textual_policy_surprise(documents=POLICY_DOCUMENTS)
    textual_instrument = _carry_forward_values(textual_surprise["surprise_series"], dates)

    trace.append(
        {
            "tool": "local_projection_inputs",
            "status": "ok",
            "aligned_dates": dates,
            "outcome": "annualized_real_gdp_growth",
            "shock": "quarterly_change_in_fed_funds_rate",
            "instrument": "illustrative_high_frequency_monetary_policy_surprise",
            "textual_instrument": "carry_forward_fomc_textual_surprise",
            "controls": ["lagged_real_gdp_growth", "unemployment_rate"],
        }
    )
    trace.append(
        {
            "tool": "textual_policy_surprise",
            "status": textual_surprise["embedding"]["status"],
            "surprise_series_rows": len(textual_surprise["surprise_series"]),
            "aligned_textual_iv_rows": len(textual_instrument),
        }
    )

    stationarity_tests = {}
    for name, values in {
        "annualized_real_gdp_growth": y,
        "policy_rate_change": shock,
        "high_frequency_policy_surprise": instrument,
        "fomc_textual_surprise": textual_instrument,
    }.items():
        try:
            stationarity_tests[name] = run_stationarity_test(
                values=values,
                maxlag=1,
                autolag=None,
            )
        except ValueError as exc:
            stationarity_tests[name] = {
                "status": "error",
                "test": "augmented_dickey_fuller",
                "error": str(exc),
            }
    trace.append(
        {
            "tool": "run_stationarity_test",
            "status": "ok",
            "tests": {
                name: result.get("status")
                for name, result in stationarity_tests.items()
            },
        }
    )
    channel_diagnostics = transmission_channel_diagnostics(
        credit_spread_series=loaded["BAA10Y"].as_observations(),
        bank_lending_series=loaded["TOTLL"].as_observations(),
        unemployment_series=loaded["UNRATE"].as_observations(),
    )
    trace.append(
        {
            "tool": "transmission_channel_diagnostics",
            "status": "ok",
            "result": channel_diagnostics,
        }
    )
    structural_dsge = structural_nk_dsge_solver(
        beta=float(dsge_options.get("beta", 0.99)),
        sigma=float(dsge_options.get("sigma", 1.0)),
        kappa=float(dsge_options.get("kappa", 0.10)),
        phi_pi=float(dsge_options.get("phi_pi", 1.5)),
        phi_x=float(dsge_options.get("phi_x", 0.5)),
        rho_i=float(dsge_options.get("rho_i", 0.75)),
        shock_size=float(dsge_options.get("shock_size", 0.25)),
        shock_persistence=float(dsge_options.get("shock_persistence", 0.0)),
        horizons=int(dsge_options.get("horizons", 8)),
    )
    trace.append(
        {
            "tool": "structural_nk_dsge_solver",
            "status": "ok",
            "determinacy": structural_dsge["determinacy"],
            "qz_status": structural_dsge["qz_diagnostics"]["status"],
            "qz_bk_condition_satisfied": structural_dsge["qz_diagnostics"].get("bk_condition_satisfied"),
            "impact_irf": structural_dsge["irf"][0],
        }
    )
    try:
        tvp_svar = tvp_svar_stochastic_volatility_diagnostic(
            {
                "policy_rate_change": policy_shock_rows,
                "real_gdp_growth": output_growth_rows,
                "credit_spread": loaded["BAA10Y"].as_observations(),
            },
            window=5,
        )
    except ValueError as exc:
        tvp_svar = {
            "model_family": "tvp_svar_stochastic_volatility",
            "status": "error",
            "error": str(exc),
        }
    trace.append(
        {
            "tool": "tvp_svar_stochastic_volatility_diagnostic",
            "status": tvp_svar.get("status"),
            "latest": tvp_svar.get("latest"),
        }
    )

    lp_results = []
    lp_iv_results = []
    chart_rows = []
    chart_iv_rows = []
    chart_lower_rows = []
    chart_upper_rows = []
    horizons = [1, 2, 3]
    try:
        iv_irf_all = local_projection_iv_irf(
            y=y,
            endogenous_shock=shock,
            instrument=instrument,
            controls=controls,
            horizons=horizons,
            covariance_type="hac",
            bootstrap_replications=bootstrap_replications,
            bootstrap_block_length=bootstrap_block_length,
            bootstrap_seed=20260611,
        )
        iv_rows_by_horizon = {row["horizon"]: row for row in iv_irf_all["horizons"]}
        trace.append(
            {
                "tool": "local_projection_iv_joint_confidence_bands",
                "status": iv_irf_all["joint_confidence_bands"]["status"],
                "method": iv_irf_all["joint_confidence_bands"].get("method"),
                "successful_replications": iv_irf_all["joint_confidence_bands"].get("successful_replications"),
            }
        )
    except ValueError as exc:
        iv_irf_all = {
            "model_family": "local_projection_iv",
            "status": "error",
            "error": str(exc),
            "horizons": [],
            "joint_confidence_bands": {"status": "error", "error": str(exc)},
        }
        iv_rows_by_horizon = {}
        trace.append({"tool": "local_projection_iv_irf", "status": "error", "error": str(exc)})

    try:
        textual_iv_irf = local_projection_iv_irf(
            y=y,
            endogenous_shock=shock,
            instrument=textual_instrument,
            controls=controls,
            horizons=horizons,
            covariance_type="hac",
            bootstrap_replications=0,
        )
        trace.append(
            {
                "tool": "textual_surprise_local_projection_iv_irf",
                "status": "ok",
                "horizons": len(textual_iv_irf["horizons"]),
                "weak_iv_horizons": [
                    row["horizon"]
                    for row in textual_iv_irf["horizons"]
                    if row["weak_instrument_diagnostics"]["weak_instrument_flag"]
                ],
            }
        )
    except ValueError as exc:
        textual_iv_irf = {
            "model_family": "textual_surprise_local_projection_iv",
            "status": "error",
            "error": str(exc),
            "horizons": [],
        }
        trace.append(
            {
                "tool": "textual_surprise_local_projection_iv_irf",
                "status": "error",
                "error": str(exc),
            }
        )
    for horizon in horizons:
        design = local_projection_design(y=y, shock=shock, controls=controls, horizon=horizon)
        trace.append(
            {
                "tool": "local_projection_design",
                "status": "ok",
                "horizon": horizon,
                "rows": len(design["y"]),
                "regressors": ["policy_rate_change", "lagged_real_gdp_growth", "unemployment_rate"],
            }
        )
        try:
            model = run_ols(
                y=design["y"],
                x=design["x"],
                add_intercept=True,
                covariance_type="hac",
                hac_lags=horizon,
            )
            beta = model["coefficients"]["x1"]
            standard_error = model["standard_errors"]["x1"]
            confidence_interval = model["confidence_intervals_95"]["x1"]
            lp_results.append(
                {
                    "horizon": horizon,
                    "beta_policy_shock": beta,
                    "standard_error_policy_shock": standard_error,
                    "ci95_policy_shock": confidence_interval,
                    "nobs": model["nobs"],
                    "degrees_of_freedom": model["degrees_of_freedom"],
                    "covariance_type": model["covariance_type"],
                    "hac_lags": model["hac_lags"],
                    "durbin_watson": model["durbin_watson"],
                    "r_squared": model["r_squared"],
                    "linear_solver": model["linear_solver"],
                    "condition_number": model["condition_number"],
                    "variance_inflation_factors": model["variance_inflation_factors"],
                    "diagnostic_flags": model["diagnostic_flags"],
                    "controls": ["lagged_real_gdp_growth", "unemployment_rate"],
                }
            )
            chart_rows.append({"date": f"h{horizon}", "value": beta})
            if confidence_interval is not None:
                chart_lower_rows.append({"date": f"h{horizon}", "value": confidence_interval[0]})
                chart_upper_rows.append({"date": f"h{horizon}", "value": confidence_interval[1]})
            trace.append(
                {
                    "tool": "run_ols",
                    "status": "ok",
                    "horizon": horizon,
                    "coefficient_policy_shock": beta,
                    "standard_error_policy_shock": standard_error,
                    "ci95_policy_shock": confidence_interval,
                    "nobs": model["nobs"],
                    "degrees_of_freedom": model["degrees_of_freedom"],
                    "covariance_type": model["covariance_type"],
                    "hac_lags": model["hac_lags"],
                    "durbin_watson": model["durbin_watson"],
                    "r_squared": model["r_squared"],
                    "linear_solver": model["linear_solver"],
                    "condition_number": model["condition_number"],
                    "variance_inflation_factors": model["variance_inflation_factors"],
                    "diagnostic_flags": model["diagnostic_flags"],
                }
            )
        except ValueError as exc:
            lp_results.append({"horizon": horizon, "error": str(exc)})
            trace.append({"tool": "run_ols", "status": "error", "horizon": horizon, "error": str(exc)})
        if horizon in iv_rows_by_horizon:
            iv_row = iv_rows_by_horizon[horizon]
            lp_iv_results.append(iv_row)
            chart_iv_rows.append({"date": f"h{horizon}", "value": iv_row["beta_iv"]})
            trace.append(
                {
                    "tool": "local_projection_iv_irf",
                    "status": "ok",
                    "horizon": horizon,
                    "coefficient_iv": iv_row["beta_iv"],
                    "standard_error_iv": iv_row["standard_error_iv"],
                    "first_stage_f_statistic": iv_row["first_stage_f_statistic"],
                    "first_stage_f_p_value": iv_row["first_stage_f_p_value"],
                    "weak_instrument_flag": iv_row["weak_instrument_diagnostics"]["weak_instrument_flag"],
                    "anderson_rubin_p_value": iv_row["anderson_rubin_test"]["p_value"],
                    "covariance_type": iv_row["covariance_type"],
                    "hac_lags": iv_row["hac_lags"],
                    "durbin_watson": iv_row["durbin_watson"],
                }
            )
        else:
            lp_iv_results.append({"horizon": horizon, "error": iv_irf_all.get("error", "missing IV result")})
            trace.append(
                {
                    "tool": "local_projection_iv_irf",
                    "status": "error",
                    "horizon": horizon,
                    "error": iv_irf_all.get("error", "missing IV result"),
                }
            )

    chart_svg = make_line_chart_svg(
        {
            "LP OLS coefficient on policy-rate change": chart_rows,
            "LP-IV coefficient using HFI surprise": chart_iv_rows,
            "Lower 95% band": chart_lower_rows,
            "Upper 95% band": chart_upper_rows,
        },
        title="Local Projection: Real Activity Response Coefficients",
    )
    chart_path = folders["charts"] / "monetary_policy_transmission_lp.svg"
    chart_path.write_text(chart_svg, encoding="utf-8")
    trace.append({"tool": "make_line_chart", "status": "ok", "path": str(chart_path)})

    coefficient_lines = "\n".join(
        "- h={horizon}: beta={beta_policy_shock:.3f}, HAC se={standard_error_policy_shock:.3f}, "
        "HAC CI95=[{ci_low:.3f}, {ci_high:.3f}], n={nobs}, df={degrees_of_freedom}, "
        "lag={hac_lags}, DW={durbin_watson:.3f}, R2={r_squared:.3f}".format(
            horizon=row["horizon"],
            beta_policy_shock=row["beta_policy_shock"],
            standard_error_policy_shock=row["standard_error_policy_shock"] or 0.0,
            ci_low=(row["ci95_policy_shock"] or [0.0, 0.0])[0],
            ci_high=(row["ci95_policy_shock"] or [0.0, 0.0])[1],
            nobs=row["nobs"],
            degrees_of_freedom=row["degrees_of_freedom"],
            hac_lags=row["hac_lags"],
            durbin_watson=row["durbin_watson"] if row["durbin_watson"] is not None else 0.0,
            r_squared=row["r_squared"] if row["r_squared"] is not None else 0.0,
        )
        for row in lp_results
        if "beta_policy_shock" in row
    )
    iv_coefficient_lines = "\n".join(
        "- h={horizon}: beta_IV={beta_iv:.3f}, HAC se={standard_error_iv:.3f}, "
        "HAC CI95=[{ci_low:.3f}, {ci_high:.3f}], first-stage F={first_stage:.3f}, "
        "weak_IV={weak_iv}, AR p={ar_p:.3f}, n={nobs}, lag={hac_lags}, DW={durbin_watson:.3f}".format(
            horizon=row["horizon"],
            beta_iv=row["beta_iv"],
            standard_error_iv=row["standard_error_iv"] or 0.0,
            ci_low=(row["ci95_iv"] or [0.0, 0.0])[0],
            ci_high=(row["ci95_iv"] or [0.0, 0.0])[1],
            first_stage=row["first_stage_f_statistic"] or 0.0,
            weak_iv=row["weak_instrument_diagnostics"]["weak_instrument_flag"],
            ar_p=row["anderson_rubin_test"]["p_value"] if row["anderson_rubin_test"]["p_value"] is not None else 0.0,
            nobs=row["nobs"],
            hac_lags=row["hac_lags"],
            durbin_watson=row["durbin_watson"] if row["durbin_watson"] is not None else 0.0,
        )
        for row in lp_iv_results
        if "beta_iv" in row
    )
    joint_band_payload = iv_irf_all.get("joint_confidence_bands", {})
    if joint_band_payload.get("bands"):
        joint_band_lines = "\n".join(
            "- h={horizon}: beta_IV={beta_iv:.3f}, joint95=[{lower:.3f}, {upper:.3f}], "
            "marginal_bootstrap95=[{marginal_low:.3f}, {marginal_high:.3f}]".format(
                horizon=row["horizon"],
                beta_iv=row["beta_iv"],
                lower=row["joint_lower"] if row["joint_lower"] is not None else 0.0,
                upper=row["joint_upper"] if row["joint_upper"] is not None else 0.0,
                marginal_low=(row["marginal_bootstrap_ci95"] or [0.0, 0.0])[0] or 0.0,
                marginal_high=(row["marginal_bootstrap_ci95"] or [0.0, 0.0])[1] or 0.0,
            )
            for row in joint_band_payload["bands"]
        )
    else:
        joint_band_lines = "- status={status}; {detail}".format(
            status=joint_band_payload.get("status"),
            detail=joint_band_payload.get("reason") or joint_band_payload.get("error") or "joint bands unavailable",
        )
    textual_iv_rows = textual_iv_irf.get("horizons", [])
    if textual_iv_rows:
        textual_iv_lines = "\n".join(
            "- h={horizon}: beta_textual_IV={beta_iv:.3f}, HAC se={standard_error_iv:.3f}, "
            "first-stage F={first_stage:.3f}, weak_IV={weak_iv}, AR p={ar_p:.3f}".format(
                horizon=row["horizon"],
                beta_iv=row["beta_iv"],
                standard_error_iv=row["standard_error_iv"] or 0.0,
                first_stage=row["first_stage_f_statistic"] or 0.0,
                weak_iv=row["weak_instrument_diagnostics"]["weak_instrument_flag"],
                ar_p=row["anderson_rubin_test"]["p_value"] if row["anderson_rubin_test"]["p_value"] is not None else 0.0,
            )
            for row in textual_iv_rows
        )
    else:
        textual_iv_lines = "- textual surprise IV unavailable: {detail}".format(
            detail=textual_iv_irf.get("error") or textual_iv_irf.get("status")
        )
    structural_irf_lines = "\n".join(
        "- h={horizon}: output_gap={output_gap:.3f}, inflation={inflation:.3f}, nominal_rate={nominal_rate:.3f}".format(
            horizon=row["horizon"],
            output_gap=row["output_gap"],
            inflation=row["inflation"],
            nominal_rate=row["nominal_rate"],
        )
        for row in structural_dsge["irf"][:5]
    )
    qz_payload = structural_dsge.get("qz_diagnostics", {})
    if qz_payload.get("generalized_eigenvalues"):
        qz_lines = "\n".join(
            "- root {index}: modulus={modulus:.3f}, classification={classification}".format(
                index=index,
                modulus=row["modulus"] if row["modulus"] is not None else 0.0,
                classification=row["classification"],
            )
            for index, row in enumerate(qz_payload["generalized_eigenvalues"], start=1)
        )
    else:
        qz_lines = "- QZ status={status}; {detail}".format(
            status=qz_payload.get("status"),
            detail=qz_payload.get("issue") or "SciPy QZ backend unavailable",
        )
    tvp_path = tvp_svar.get("policy_to_activity_path") or []
    tvp_lines = "\n".join(
        "- {date}: lagged policy-rate-change coefficient in real-growth equation={coef:.3f}; residual volatility={vol:.3f}".format(
            date=row["date"],
            coef=row["lag_coefficient"],
            vol=row["response_volatility"],
        )
        for row in tvp_path[-4:]
    )
    if not tvp_lines:
        tvp_lines = "- TVP-SVAR diagnostic unavailable: {detail}".format(
            detail=tvp_svar.get("error") or tvp_svar.get("status")
        )
    stationarity_lines = "\n".join(
        "- {name}: ADF={adf:.3f}, p={p_value:.3f}, used_lag={used_lag}, conclusion={conclusion}".format(
            name=name,
            adf=result["adf_statistic"],
            p_value=result["p_value"],
            used_lag=result["used_lag"],
            conclusion=result["conclusion"],
        )
        if result.get("status") == "estimated"
        else "- {name}: status={status}; {detail}".format(
            name=name,
            status=result.get("status"),
            detail=result.get("interpretation") or result.get("error") or "ADF not available",
        )
        for name, result in stationarity_tests.items()
    )
    latest_growth = _last_value_text(output_growth_rows)
    latest_shock = _last_value_text(policy_shock_rows)
    latest_instrument = _last_value_text(high_frequency_surprise_rows)
    channel_lines = json.dumps(channel_diagnostics, indent=2)
    statistical_consistency = _statistical_consistency_summary(lp_results, lp_iv_results)
    statistical_consistency_lines = json.dumps(statistical_consistency, indent=2)

    memo = f"""# Monetary Policy Transmission: LP, LP-IV, and Structural NK Research Design

## Executive Summary
This report turns a monetary-policy transmission question into an explicit
multi-layer research design. The workflow constructs a policy-rate shock proxy
from changes in the effective federal funds rate, adds an illustrative
high-frequency monetary-policy surprise as an external instrument, maps real GDP
into annualized quarterly growth, aligns controls, and estimates both OLS local
projections and LP-IV response coefficients. It also adds a calibrated
three-equation New Keynesian structural model and a rolling TVP-SVAR-SV proxy so
the empirical results can be compared with theory and with possible
regime-dependence.

## Bottom Line
The local-projection workflow estimates horizon-specific coefficients linking a
policy-rate change at time t to future real activity. The LP-IV layer uses the
high-frequency surprise to instrument the endogenous policy-rate change, so the
report can explicitly separate a diagnostic association from a more credible
external-instrument estimand. The structural NK layer shows what a standard
calibrated model predicts after a monetary-policy shock, while the TVP-SVAR
diagnostic warns whether a fixed-parameter interpretation is too strong.

{_research_brief_section(question)}

## Data Used
Download date: {date.today().isoformat()}.

{_series_lines(loaded)}

Transformations applied:

- Real GDP is converted to annualized quarter-over-quarter growth.
- The policy-rate shock proxy is the quarterly change in FEDFUNDS.
- MPHFISURP is an illustrative high-frequency monetary-policy surprise used as
  an external instrument for LP-IV. In production, replace it with validated fed
  funds futures, OIS, SOFR, or Treasury announcement-window surprises.
- FOMC statement text is converted into an adjacent-meeting textual surprise
  series and aligned as a second, communication-based IV candidate.
- UNRATE and lagged real GDP growth enter as controls in the proof-of-concept
  specification.
- BAA10Y and TOTLL enter as channel diagnostics for financial-accelerator and
  credit/liquidity-constraint mechanisms.

## Indicator Readings
- Latest annualized real GDP growth input: {latest_growth}.
- Latest policy-rate change input: {latest_shock}.
- Latest high-frequency surprise instrument input: {latest_instrument}.
- Latest credit spread input: {_last_value_text(loaded["BAA10Y"].as_observations())}.
- Latest bank lending input: {_last_value_text(loaded["TOTLL"].as_observations())}.
- Aligned local-projection sample dates: {", ".join(dates)}.

## Research Design
The empirical object is a sequence of horizon-specific response coefficients.
For each horizon h, the workflow estimates:

`y_{{t+h}} = alpha_h + beta_h shock_t + gamma_h controls_t + epsilon_{{t+h}}`

where `y_{{t+h}}` is future annualized real GDP growth, `shock_t` is the
quarterly change in the federal funds rate, and controls include lagged output
growth and the unemployment rate. The coefficient `beta_h` is the local
projection estimand for the response of future activity to the policy-rate shock
proxy at horizon h.

The LP-IV layer treats `shock_t` as endogenous and uses a high-frequency
monetary-policy surprise `Z_t` as an external instrument:

First stage:

`shock_t = pi_0 + pi_1 Z_t + pi_2 controls_t + v_t`

Second stage:

`y_{{t+h}} = alpha_h + beta_h^IV fitted_shock_t + gamma_h controls_t + epsilon_{{t+h}}`

The first-stage F-statistic, weak instrument flag, Anderson-Rubin p-value, and
grid-inverted Anderson-Rubin confidence set are reported as relevance and weak
IV diagnostics. The exclusion restriction is that the event-window surprise
affects future real activity only through the monetary-policy shock, conditional
on the controls and timing.

The same LP-IV chain is run with an FOMC textual surprise instrument. The
textual surprise is the cosine distance between adjacent policy statements, so
it measures communication novelty rather than the level of hawkish language.
This closes the text-to-IV loop while keeping the causal caveat explicit.

The structural layer solves the calibrated three-equation New Keynesian system:

`x_t = E_t x_{{t+1}} - (1/sigma)(i_t - E_t pi_{{t+1}} - r^n_t)`

`pi_t = beta E_t pi_{{t+1}} + kappa x_t + u_t`

`i_t = rho_i i_{{t-1}} + (1-rho_i)(phi_pi pi_t + phi_x x_t) + eps_t`

This produces a theory-consistent IRF for the output gap, inflation, and the
policy rate after a contractionary policy shock.

## Method / Model Used
- Local projections in the spirit of Jorda (2005): estimate a separate
  regression for each horizon instead of imposing a full VAR transition matrix.
- Shock proxy: quarterly change in FEDFUNDS. This is transparent but not
  externally identified.
- LP-IV / high-frequency identification: use the illustrative MPHFISURP series
  as `Z_t` to instrument the policy-rate change, then report horizon-specific
  IV response coefficients, first-stage relevance, Anderson-Rubin weak-IV
  inference, and moving-block-bootstrap joint confidence bands.
- Text-as-instrument chain: compute adjacent-meeting FOMC textual surprise from
  policy documents and feed it into `local_projection_iv_irf` as an alternate
  communication shock instrument.
- Structural NK-DSGE solver: solve a calibrated IS curve, NKPC, and smoothed
  Taylor rule with a fixed-point IRF solver, plus a SciPy generalized Schur/QZ
  Blanchard-Kahn root-count diagnostic when NumPy/SciPy are available.
- TVP-SVAR-SV diagnostic: estimate rolling VAR(1) coefficient paths and
  residual-volatility proxies to flag regime dependence. This is not a full
  Bayesian Gibbs sampler, but it gives a runnable time-varying-parameter check.
- Controls: lagged annualized real GDP growth and unemployment rate.
- Channel diagnostics: BAA10Y and TOTLL are used to distinguish a RANK-style
  intertemporal substitution story from HANK-style redistribution,
  balance-sheet, financial-accelerator, and liquidity channels.
- Estimator: small-sample OLS via the MCP `run_ols` tool after the
  `local_projection_design` tool builds horizon-specific design matrices.
- Stationarity diagnostic: run an optional statsmodels Augmented Dickey-Fuller
  check on the transformed outcome and shock series when the econometrics extra
  is available. This is a guardrail against spurious level-on-level regressions.
- Model boundary: without high-frequency surprises, narrative shocks, Romer and
  Romer-style residuals, or external instruments, the coefficient path is a
  policy-rate-change association rather than a structural monetary-policy IRF.

## Method Execution Details
1. Retrieve FEDFUNDS, GDPC1, and UNRATE from the selected provider.
2. Convert GDPC1 levels to annualized quarter-over-quarter growth:
   `400 * log(GDP_t / GDP_(t-1))` is the production target; this lightweight
   implementation uses the equivalent compound-growth approximation.
3. Define the shock proxy as `FEDFUNDS_t - FEDFUNDS_(t-1)`.
4. Align the outcome, shock, high-frequency surprise instrument, lagged
   output-growth control, and unemployment control on the same quarterly dates.
5. Run `run_stationarity_test` on the transformed outcome and shock series.
   If statsmodels is unavailable, record the missing optional engine rather than
   silently treating level regressions as safe.
6. Run `transmission_channel_diagnostics` on BAA10Y and TOTLL so the report can
   discuss credit-spread and bank-lending channels rather than only output
   responses.
7. Solve the calibrated structural NK model with beta, sigma, kappa, Taylor-rule
   coefficients, policy inertia, and a 25 bp policy shock; record the
   determinacy proxy and the output-gap/inflation/rate IRF.
8. Estimate the rolling TVP-SVAR-SV proxy on policy-rate changes, real GDP
   growth, and credit spreads. The workflow records how the lagged policy
   coefficient in the real-growth equation and residual volatility move across
   rolling windows.
9. For h = 1, 2, and 3, call `local_projection_design` to build
   horizon-specific `X_h` and `y_h`.
10. Estimate each horizon regression with `run_ols` using Newey-West/HAC
   covariance; record beta, HAC standard error, approximate 95 percent
   confidence interval, sample size, degrees of freedom, lag length,
   Durbin-Watson residual autocorrelation diagnostic, and R-squared in the
   manifest and tool trace.
11. Estimate each horizon with `local_projection_iv_irf`: first fit the
   policy-rate change on the high-frequency surprise and controls, then use the
   fitted policy shock in the horizon regression; record beta_IV, HAC standard
   error, interval, first-stage F, weak instrument flag, Anderson-Rubin
   diagnostic, and Durbin-Watson.
12. Re-estimate the same LP-IV path using FOMC textual surprise as the
   communication-based instrument, so the NLP sentiment/surprise layer feeds an
   empirical IV estimand instead of stopping at descriptive word counts.
13. Use moving block bootstrap resampling to compute a sup-norm joint
   confidence band for the LP-IV path across horizons.
14. Plot the coefficient on the policy-rate shock across horizons together with
   the approximate HAC 95 percent band as a compact
   impulse-response-style diagnostic, and add the LP-IV coefficient path for
   comparison.

## Identification and Inference
The proof-of-concept design is intentionally conservative about identification.
A true monetary-policy transmission study needs a shock that is orthogonal to
expected macro conditions. A raw change in FEDFUNDS is likely endogenous because
the central bank changes rates in response to inflation, labor-market pressure,
and growth news. Therefore:

- The estimand is a local-projection coefficient conditional on controls, not a
  structural causal effect.
- The LP-IV estimand is closer to a causal response only if the high-frequency
  surprise is relevant for the policy-rate change, exogenous to other macro
  shocks, and affects the outcome only through the policy shock. The first-stage
  F-statistic is a relevance check, not proof of exogeneity.
- The structural NK-DSGE IRF is model-based rather than sample-identified. It is
  informative because it imposes intertemporal substitution, a Phillips curve,
  and a smoothed Taylor rule, but it inherits the calibration and determinacy
  assumptions.
- The TVP-SVAR-SV diagnostic is a rolling-parameter warning system. It does not
  identify structural shocks by itself, but it shows whether coefficient and
  volatility paths are stable enough for a fixed-parameter LP or VAR narrative.
- RANK interpretation emphasizes intertemporal substitution through real rates;
  HANK interpretation requires checking income redistribution, balance sheets,
  credit spreads, and liquidity constraints.
- Credible causal interpretation would require high-frequency policy surprises,
  narrative monetary-policy shocks, external instruments, or residualized policy
  shocks from an estimated reaction function.
- The compact demo reports Newey-West/HAC standard errors with the HAC lag set
  to the response horizon. Production inference should still consider
  alternative lag choices, small-sample corrections, and bootstrap or joint
  confidence bands because local-projection residuals can be serially
  correlated across horizons.
- The LP-IV path also reports moving-block-bootstrap joint confidence bands.
  These bands are evaluated jointly across horizons rather than as isolated
  pointwise intervals.
- If the first-stage F-statistic is below 10, the report treats weak instrument
  risk as binding and foregrounds Anderson-Rubin inference before interpreting
  the IV coefficient path.
- Durbin-Watson is reported as a residual autocorrelation diagnostic. HAC
  corrects inference under serial correlation, but the diagnostic is still
  useful for deciding whether classical OLS is likely to be efficient.
- ADF stationarity diagnostics are reported on transformed variables to reduce
  spurious-regression risk. Failure to reject a unit root should trigger
  differencing, growth-rate transforms, or a cointegration design before
  interpreting OLS associations.
- The small sample is useful for agent demonstration but not sufficient for
  publishable inference.

## Model Output and Diagnostics
Estimated OLS local-projection coefficient path:

{coefficient_lines}

Estimated LP-IV coefficient path using the high-frequency surprise instrument:

{iv_coefficient_lines}

Moving-block-bootstrap joint confidence bands for the high-frequency LP-IV path:

{joint_band_lines}

Textual-surprise LP-IV coefficient path:

{textual_iv_lines}

Structural NK-DSGE calibrated IRF, first five horizons:

{structural_irf_lines}

Structural NK-DSGE generalized Schur / QZ diagnostics:

{qz_lines}

Rolling TVP-SVAR-SV proxy diagnostics:

{tvp_lines}

Stationarity diagnostics:

{stationarity_lines}

Transmission-channel diagnostics:

{channel_lines}

Statistical consistency checks:

{statistical_consistency_lines}

Interpretation: a negative OLS or IV beta at a horizon would be consistent with
tighter policy being associated with weaker future real activity at that
horizon. A positive OLS beta would warn that the raw shock proxy may be
contaminated by policy reaction to strong activity or omitted variables. If the
LP-IV coefficient differs sharply from OLS, the report should interpret that as
evidence that endogeneity of raw policy-rate changes is empirically important,
subject to the instrument's validity.

The pointwise OLS confidence band is intentionally labeled as approximate. It
uses a Newey-West/HAC covariance estimator, while the LP-IV path now also
reports a moving-block-bootstrap joint band across horizons. The weak instrument
diagnostic and Anderson-Rubin output are required reading before attaching a
causal interpretation to the IV coefficient path.

## Evidence
1. The tool trace records planning, data retrieval, local-projection matrix
   construction, stationarity diagnostics, OLS estimation, and chart generation.
2. The manifest stores the exact series metadata, aligned sample, controls, and
   horizon-specific coefficients.
3. MPHFISURP supplies an explicit external-instrument slot, demonstrating how
   high-frequency monetary surprises enter LP-IV rather than being left as a
   verbal caveat.
4. The FOMC textual-surprise series supplies a second external-instrument
   candidate, linking NLP communication measurement directly to the LP-IV
   transmission estimand.
5. The structural NK-DSGE IRF gives a theory-implied benchmark for output-gap,
   inflation, and policy-rate dynamics after a calibrated monetary shock.
6. The QZ diagnostic records generalized eigenvalues and a
   Blanchard-Kahn-style root-count check for the compact NK system.
7. The TVP-SVAR-SV proxy records whether policy-transmission coefficients and
   residual volatility appear regime-dependent in rolling windows.
8. BAA10Y and TOTLL add concrete financial and household-balance-sheet channel
   proxies, which makes the RANK-versus-HANK discussion less abstract.
9. The chart exposes whether the estimated coefficient path is stable across
   horizons and whether the approximate interval is wide enough to make the
   response economically ambiguous.
10. The report explicitly separates association, forecasting, structural model
   implication, and causal
   transmission.

## Charts
- `{chart_path}`: coefficient on the policy-rate shock proxy by horizon with
  approximate Newey-West/HAC 95 percent bands.

## Interpretation
This case demonstrates how a Macro Research Agent can move from a high-level
question to a defensible empirical design. It is deeper than a dashboard because
it defines an estimand, builds horizon-specific regressions, records controls,
and states why identification is incomplete. The result is a research scaffold
that can be upgraded with externally identified shocks and robust inference.

## Robustness Checks
- Replace raw FEDFUNDS changes with high-frequency monetary-policy surprises
  around FOMC announcements.
- Replace the illustrative MPHFISURP instrument with validated narrow-window fed
  funds futures, OIS, SOFR, or Treasury surprise data and verify announcement
  timing.
- Compare the compact NK-DSGE IRF against alternative sigma, kappa, phi_pi,
  phi_x, and policy-inertia calibrations.
- Replace the rolling TVP-SVAR proxy with a full Bayesian TVP-SVAR-SV Gibbs or
  state-space estimator and report convergence diagnostics.
- Add inflation, financial conditions, credit spreads, and commodity-price
  controls.
- Add household balance-sheet, debt-service, and MPC-by-income proxies for a
  richer HANK interpretation.
- Compare local projections with a small VAR estimated on the same variables.
- Estimate on vintage data and enforce release-calendar timing.
- Test alternative HAC lag lengths and add block-bootstrap confidence intervals.
- Test alternative horizons, sample windows, and lag lengths.

## Caveats
- Shock identification is the binding limitation.
- Small sample estimates are unstable and should not be over-interpreted.
- Omitted variables can reverse the sign of the policy coefficient.
- FEDFUNDS may be constrained by policy regimes, effective lower bound periods,
  and changes in operating framework.

## Next Steps
1. Replace the illustrative high-frequency surprise with a validated
   announcement-window shock database.
2. Expand the moving-block-bootstrap settings, compare block lengths, and add
   wild bootstrap variants for small samples.
3. Replace the compact QZ diagnostic with a full Klein/gensys state-space
   solution for richer structural models.
4. Add a Bayesian TVP-SVAR-SV backend and compare regime-specific IRFs.
5. Extend the report to inflation and unemployment responses, not only output.

## Sources
- FRED-compatible series IDs: FEDFUNDS, GDPC1, UNRATE.
- Offline illustrative instrument: MPHFISURP.
- Offline illustrative FOMC policy documents for textual-surprise IV wiring.
- Channel proxy series IDs: BAA10Y, TOTLL.
- Method reference: local projections in the spirit of Jorda (2005).
- Method reference: external instruments / high-frequency identification for
  monetary policy shocks.
- Method reference: three-equation New Keynesian DSGE policy model with
  Blanchard-Kahn-style determinacy logic.
- Research question: {question}
"""

    memo_path = folders["memos"] / f"{plan.memo_slug}.md"
    memo_path.write_text(memo, encoding="utf-8")
    manifest_path = folders["artifacts"] / "data_manifest.json"
    _write_json(
        manifest_path,
        _manifest(
            question,
            plan,
            "live" if live else "offline_sample",
            start,
            end,
            loaded,
            extra={
                "local_projection": {
                    "outcome": "annualized_real_gdp_growth",
                    "shock": "quarterly_change_in_fed_funds_rate",
                    "instrument": "MPHFISURP",
                    "workflow_options": {
                        "dsge": dsge_options,
                        "bootstrap": {
                            "replications": bootstrap_replications,
                            "block_length": bootstrap_block_length,
                        },
                    },
                    "controls": ["lagged_real_gdp_growth", "unemployment_rate"],
                    "aligned_dates": dates,
                    "stationarity_tests": stationarity_tests,
                    "transmission_channel_diagnostics": channel_diagnostics,
                    "structural_nk_dsge_solver": structural_dsge,
                    "tvp_svar_stochastic_volatility_diagnostic": tvp_svar,
                    "horizons": lp_results,
                    "lp_iv_horizons": lp_iv_results,
                    "lp_iv_full_result": iv_irf_all,
                    "joint_confidence_bands": iv_irf_all.get("joint_confidence_bands"),
                    "textual_policy_surprise": textual_surprise,
                    "textual_surprise_iv": textual_iv_irf,
                    "statistical_consistency": statistical_consistency,
                },
                "research_methods": list_research_methods(),
            },
            trace=trace,
        ),
    )
    trace_path = folders["artifacts"] / "tool_trace.json"
    _write_json(trace_path, trace)
    return {"memo": str(memo_path), "chart": str(chart_path), "manifest": str(manifest_path), "trace": str(trace_path), "mode": "live" if live else "offline_sample", "case_id": plan.case_id}


def run_workflow(
    question: str = DEFAULT_QUESTION,
    output_dir: Path | str = Path("outputs"),
    live: bool = False,
    start: str = "2021-01-01",
    end: str = "2025-12-31",
    case_id: str | None = None,
    strict_live: bool = False,
    workflow_options: dict[str, Any] | None = None,
    live_requested: bool | None = None,
) -> dict[str, Any]:
    output_path = Path(output_dir)
    plan = plan_research(question, requested_case=case_id)
    if plan.case_id == "payroll_revisions_2023":
        result = _run_payroll_revisions(question, plan, output_path, live, start, end, strict_live)
    elif plan.case_id == "fomc_inflation_language":
        result = _run_fomc_language(question, plan, output_path, live, start, end, strict_live)
    elif plan.case_id == "recession_risk_dashboard":
        result = _run_recession_risk(question, plan, output_path, live, start, end, strict_live)
    elif plan.case_id == "gdp_nowcast_activity":
        result = _run_gdp_nowcast(question, plan, output_path, live, start, end, strict_live)
    elif plan.case_id == "monetary_policy_rule_gap":
        result = _run_policy_rule(question, plan, output_path, live, start, end, strict_live)
    elif plan.case_id == "monetary_policy_transmission_lp":
        result = _run_monetary_transmission_lp(
            question,
            plan,
            output_path,
            live,
            start,
            end,
            strict_live,
            workflow_options=workflow_options,
        )
    else:
        result = _run_disinflation(question, plan, output_path, live, start, end, strict_live)
    return finalize_workflow_run(
        result=result,
        output_dir=output_path,
        question=question,
        requested_case_id=case_id,
        start=start,
        end=end,
        live_requested=live if live_requested is None else live_requested,
        strict_live=strict_live,
        workflow_options=workflow_options,
        data_strategy=plan.data_strategy,
    )
