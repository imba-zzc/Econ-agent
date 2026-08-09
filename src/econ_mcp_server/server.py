from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from .artifacts import save_artifact as write_artifact
from .bea import (
    BeaDataError,
    bea_get_data as fetch_bea_data,
    bea_get_dataset_list as fetch_bea_dataset_list,
    bea_get_parameter_values as fetch_bea_parameter_values,
)
from .bls import BlsDataError, bls_get_series as fetch_bls_series
from .charts import make_line_chart_svg
from .data_catalog import data_source_catalog
from .data_sources import (
    EconDataError,
    core_us_series_catalog,
    fred_get_series as fetch_fred_series,
    fred_get_series_metadata,
    fred_get_vintage_series as fetch_fred_vintage_series,
    fred_search_series as search_fred_series,
)
from .external_engines import optional_engine_status
from .global_data import (
    eurostat_get_series as fetch_eurostat_series,
    imf_get_series as fetch_imf_series,
    oecd_get_series as fetch_oecd_series,
    world_bank_get_series as fetch_world_bank_series,
)
from .models import (
    communication_market_expectations_gap as compute_communication_market_expectations_gap,
    composite_activity_score as compute_composite_activity_score,
    dynamic_factor_nowcast as compute_dynamic_factor_nowcast,
    estimate_nkpc_parameters as compute_estimate_nkpc_parameters,
    financial_conditions_leading_signal as compute_financial_conditions_leading_signal,
    forward_looking_policy_gap as compute_forward_looking_policy_gap,
    gdp_gdi_discrepancy as compute_gdp_gdi_discrepancy,
    local_projection_design as build_local_projection_design,
    local_projection_iv_irf as estimate_local_projection_iv_irf,
    midas_bridge_design as build_midas_bridge_design,
    nkpc_pressure_decomposition as compute_nkpc_pressure_decomposition,
    policy_gap as compute_policy_gap,
    sahm_rule_indicator as compute_sahm_rule_indicator,
    structural_nk_dsge_solver as solve_structural_nk_dsge,
    time_varying_neutral_rate_policy_gap as compute_time_varying_neutral_rate_policy_gap,
    transmission_channel_diagnostics as compute_transmission_channel_diagnostics,
    tvp_svar_stochastic_volatility_diagnostic as estimate_tvp_svar_stochastic_volatility,
    umidas_bridge_estimate as estimate_umidas_bridge,
)
from .policy_docs import (
    PolicyDocsError,
    compare_policy_language as compare_fed_policy_language,
    finbert_policy_sentiment as compute_finbert_policy_sentiment,
    hawkish_dovish_index as compute_hawkish_dovish_index,
    retrieve_fed_document as fetch_fed_document,
    search_fed_communications as search_fed_docs,
    textual_policy_surprise as compute_textual_policy_surprise,
)
from .provenance import verify_run_manifest
from .provider_router import (
    query_economic_data as execute_routed_query,
    route_data_request as plan_provider_route,
)
from .research_registry import list_research_methods as list_macro_research_methods
from .transforms import compute_mom_annualized as transform_mom_annualized
from .transforms import compute_yoy as transform_yoy
from .transforms import merge_series as transform_merge_series
from .transforms import moving_average, run_iv_2sls as estimate_iv_2sls, run_ols as estimate_ols, standardize
from .transforms import run_panel_fe_ols as estimate_panel_fe_ols
from .transforms import run_stationarity_test as estimate_stationarity_test

mcp = FastMCP("Econ Research MCP", json_response=True)


def _error(message: str) -> dict[str, Any]:
    return {"ok": False, "error": message}


@mcp.resource("macro://catalog/core-us-series")
def core_us_series_resource() -> str:
    """Common U.S. macro series IDs grouped by research topic."""
    return json.dumps(core_us_series_catalog(), indent=2)


@mcp.resource("macro://catalog/data-sources")
def data_sources_resource() -> str:
    """Economic data-source capabilities and current credential readiness."""
    return json.dumps(data_source_catalog(), indent=2)


@mcp.prompt()
def macro_research_memo(question: str) -> str:
    """Prompt template for evidence-grounded macro research memos."""
    return f"""Investigate this macroeconomic research question:

{question}

The question may be a long multi-paragraph research brief. Preserve the user's
scope, geography, sample window, model preferences, robustness requirements, and
identification constraints unless the data make them infeasible.

Use available economic data tools before writing conclusions. Write a rigorous
graduate-level macro research report rather than a short answer. The report must
be long enough to document the method, assumptions, diagnostics, and limitations.
Use route_economic_data when geography, frequency, vintage, or source authority
could change the correct provider. Never invent cross-provider identifier mappings.
It must include:

1. Executive Summary and Bottom Line
2. Research Question and scope
3. Data and Sample, with series IDs, units, frequency, and download or vintage date
4. Method / Model Used, including inputs, transformations, assumptions, and output
5. Method Execution Details, explaining how each method is applied step by step
6. Estimand, Identification, and Diagnostics, stating what parameter, score, or
   diagnostic is being estimated and what assumptions would make it causal,
   predictive, structural, or merely descriptive
7. Evidence and Model Output, with chart references
8. Interpretation, separating accounting evidence, correlation, prediction, and causality
9. Robustness and Sensitivity checks
10. Limitations, including data revisions, measurement issues, and identification limits
11. Next Steps
12. Sources
"""


@mcp.tool()
def list_data_sources(available_only: bool = False) -> dict[str, Any]:
    """List supported sources, coverage, tools, vintage support, and readiness."""
    return {"ok": True, **data_source_catalog(available_only=available_only)}


@mcp.tool()
def route_economic_data(
    question: str = "",
    indicator: str | None = None,
    countries: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    frequency: str | None = None,
    vintage_date: str | None = None,
    dataset: str | None = None,
    key: str | None = None,
    filters: dict[str, Any] | None = None,
    requested_provider: str | None = None,
    require_executable: bool = False,
) -> dict[str, Any]:
    """Rank compatible official providers without downloading observations."""
    try:
        return {
            "ok": True,
            **plan_provider_route(
                question=question,
                indicator=indicator,
                countries=countries,
                start=start,
                end=end,
                frequency=frequency,
                vintage_date=vintage_date,
                dataset=dataset,
                key=key,
                filters=filters,
                requested_provider=requested_provider,
                require_executable=require_executable,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def query_economic_data(
    question: str = "",
    indicator: str | None = None,
    countries: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    frequency: str | None = None,
    vintage_date: str | None = None,
    dataset: str | None = None,
    key: str | None = None,
    filters: dict[str, Any] | None = None,
    provider: str | None = None,
    fallbacks: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Select and query a provider, with only explicitly mapped fallbacks."""
    try:
        return execute_routed_query(
            question=question,
            indicator=indicator,
            countries=countries,
            start=start,
            end=end,
            frequency=frequency,
            vintage_date=vintage_date,
            dataset=dataset,
            key=key,
            filters=filters,
            provider=provider,
            fallbacks=fallbacks,
        )
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def world_bank_get_series(
    indicator: str,
    countries: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    frequency: str | None = None,
) -> dict[str, Any]:
    """Fetch and normalize World Bank Indicators API observations."""
    try:
        return {
            "ok": True,
            **fetch_world_bank_series(indicator, countries, start, end, frequency),
        }
    except (EconDataError, ValueError) as exc:
        return _error(str(exc))


@mcp.tool()
def imf_get_series(
    indicator: str,
    countries: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
) -> dict[str, Any]:
    """Fetch and normalize IMF DataMapper observations."""
    try:
        return {"ok": True, **fetch_imf_series(indicator, countries, start, end)}
    except (EconDataError, ValueError) as exc:
        return _error(str(exc))


@mcp.tool()
def oecd_get_series(
    dataset: str,
    key: str = ".",
    start: str | None = None,
    end: str | None = None,
) -> dict[str, Any]:
    """Fetch and normalize an OECD SDMX-CSV dataflow query."""
    try:
        return {"ok": True, **fetch_oecd_series(dataset, key, start, end)}
    except (EconDataError, ValueError) as exc:
        return _error(str(exc))


@mcp.tool()
def eurostat_get_series(
    dataset: str,
    filters: dict[str, Any] | None = None,
    start: str | None = None,
    end: str | None = None,
) -> dict[str, Any]:
    """Fetch and normalize a Eurostat JSON-stat dataset query."""
    try:
        return {"ok": True, **fetch_eurostat_series(dataset, filters, start, end)}
    except (EconDataError, ValueError) as exc:
        return _error(str(exc))


@mcp.tool()
def fred_search_series(query: str, limit: int = 10) -> dict[str, Any]:
    """Search FRED series metadata by natural-language query."""
    try:
        return {"ok": True, **search_fred_series(query=query, limit=limit)}
    except EconDataError as exc:
        return _error(str(exc))


@mcp.tool()
def fred_get_metadata(series_id: str) -> dict[str, Any]:
    """Fetch FRED metadata for one series ID."""
    try:
        return {"ok": True, **fred_get_series_metadata(series_id=series_id)}
    except EconDataError as exc:
        return _error(str(exc))


@mcp.tool()
def fred_get_series(
    series_id: str,
    observation_start: str | None = None,
    observation_end: str | None = None,
    units: str | None = None,
    frequency: str | None = None,
    aggregation_method: str | None = None,
    realtime_start: str | None = None,
    realtime_end: str | None = None,
    limit: int | None = None,
) -> dict[str, Any]:
    """Fetch observations for a FRED or ALFRED series."""
    try:
        return {
            "ok": True,
            **fetch_fred_series(
                series_id=series_id,
                observation_start=observation_start,
                observation_end=observation_end,
                units=units,
                frequency=frequency,
                aggregation_method=aggregation_method,
                realtime_start=realtime_start,
                realtime_end=realtime_end,
                limit=limit,
            ),
        }
    except EconDataError as exc:
        return _error(str(exc))


@mcp.tool()
def fred_get_vintage_series(
    series_id: str,
    vintage_date: str,
    observation_start: str | None = None,
    observation_end: str | None = None,
) -> dict[str, Any]:
    """Fetch observations for a series as known on one vintage date."""
    try:
        return {
            "ok": True,
            **fetch_fred_vintage_series(
                series_id=series_id,
                vintage_date=vintage_date,
                observation_start=observation_start,
                observation_end=observation_end,
            ),
        }
    except EconDataError as exc:
        return _error(str(exc))


@mcp.tool()
def bls_get_series(series_ids: list[str], start_year: int, end_year: int) -> dict[str, Any]:
    """Fetch one or more BLS series through the public API."""
    try:
        return {"ok": True, **fetch_bls_series(series_ids, start_year, end_year)}
    except BlsDataError as exc:
        return _error(str(exc))


@mcp.tool()
def bea_get_dataset_list() -> dict[str, Any]:
    """List BEA API datasets."""
    try:
        return {"ok": True, **fetch_bea_dataset_list()}
    except BeaDataError as exc:
        return _error(str(exc))


@mcp.tool()
def bea_get_parameter_values(dataset_name: str, parameter_name: str) -> dict[str, Any]:
    """List allowed values for a BEA dataset parameter."""
    try:
        return {
            "ok": True,
            **fetch_bea_parameter_values(
                dataset_name=dataset_name,
                parameter_name=parameter_name,
            ),
        }
    except BeaDataError as exc:
        return _error(str(exc))


@mcp.tool()
def bea_get_data(dataset_name: str, parameters: dict[str, Any]) -> dict[str, Any]:
    """Fetch BEA data using a dataset name and parameter dictionary."""
    try:
        return {"ok": True, **fetch_bea_data(dataset_name=dataset_name, parameters=parameters)}
    except BeaDataError as exc:
        return _error(str(exc))


@mcp.tool()
def search_fed_communications(query: str, feed: str = "all", limit: int = 10) -> dict[str, Any]:
    """Search recent Federal Reserve policy communications from official feeds."""
    try:
        return {"ok": True, **search_fed_docs(query=query, feed=feed, limit=limit)}
    except PolicyDocsError as exc:
        return _error(str(exc))


@mcp.tool()
def retrieve_fed_document(url: str, max_chars: int = 8000) -> dict[str, Any]:
    """Retrieve and clean a Federal Reserve HTML document."""
    try:
        return {"ok": True, **fetch_fed_document(url=url, max_chars=max_chars)}
    except PolicyDocsError as exc:
        return _error(str(exc))


@mcp.tool()
def compare_policy_language(documents: list[dict[str, str]], terms: list[str]) -> dict[str, Any]:
    """Count selected terms across Federal Reserve documents."""
    return {"ok": True, **compare_fed_policy_language(documents=documents, terms=terms)}


@mcp.tool()
def hawkish_dovish_index(
    documents: list[dict[str, str]],
    use_embeddings: bool = False,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    cloud_provider: str | None = None,
    cloud_model: str | None = None,
) -> dict[str, Any]:
    """Compute a hawkish-dovish FOMC communication index and shock series."""
    return {
        "ok": True,
        **compute_hawkish_dovish_index(
            documents=documents,
            use_embeddings=use_embeddings,
            model_name=model_name,
            cloud_provider=cloud_provider,
            cloud_model=cloud_model,
        ),
    }


@mcp.tool()
def finbert_policy_sentiment(
    documents: list[dict[str, str]],
    model_name: str = "yiyanghkust/finbert-tone",
    local_files_only: bool = False,
    device: int | None = None,
    cloud_provider: str | None = None,
    cloud_model: str | None = None,
) -> dict[str, Any]:
    """Run FinBERT-style sentence sentiment, with deterministic lexical fallback."""
    return {
        "ok": True,
        **compute_finbert_policy_sentiment(
            documents=documents,
            model_name=model_name,
            local_files_only=local_files_only,
            device=device,
            cloud_provider=cloud_provider,
            cloud_model=cloud_model,
        ),
    }


@mcp.tool()
def textual_policy_surprise(
    documents: list[dict[str, str]],
    use_embeddings: bool = False,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    cloud_provider: str | None = None,
    cloud_model: str | None = None,
) -> dict[str, Any]:
    """Compute adjacent FOMC-document cosine-distance textual surprise series."""
    return {
        "ok": True,
        **compute_textual_policy_surprise(
            documents=documents,
            use_embeddings=use_embeddings,
            model_name=model_name,
            cloud_provider=cloud_provider,
            cloud_model=cloud_model,
        ),
    }


@mcp.tool()
def list_research_methods() -> dict[str, Any]:
    """List macroeconomic methods and research references used by this project."""
    return {"ok": True, "methods": list_macro_research_methods()}


@mcp.tool()
def econometrics_engine_status() -> dict[str, Any]:
    """Report optional econometrics, embedding, and Julia bridge engine availability."""
    return {"ok": True, **optional_engine_status()}


@mcp.tool()
def sahm_rule_indicator(unemployment: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute a Sahm-rule-style recession indicator from unemployment observations."""
    return {"ok": True, "indicator": compute_sahm_rule_indicator(unemployment)}


@mcp.tool()
def composite_activity_score(
    series: dict[str, list[dict[str, Any]]],
    weights: dict[str, float],
    method: str = "dynamic_factor",
) -> dict[str, Any]:
    """Compute a lightweight nowcast-style composite activity score."""
    return {"ok": True, "score": compute_composite_activity_score(series=series, weights=weights, method=method)}


@mcp.tool()
def dynamic_factor_nowcast(
    series: dict[str, list[dict[str, Any]]],
    weights: dict[str, float] | None = None,
    transition_phi: float = 0.85,
    state_noise: float = 0.20,
    observation_noise: float = 0.50,
) -> dict[str, Any]:
    """Estimate a one-factor activity nowcast with ragged-edge Kalman filtering."""
    try:
        return {
            "ok": True,
            "nowcast": compute_dynamic_factor_nowcast(
                series=series,
                weights=weights,
                transition_phi=transition_phi,
                state_noise=state_noise,
                observation_noise=observation_noise,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def policy_gap(
    actual_policy_rate: list[dict[str, Any]],
    inflation_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compare an actual policy rate with a Taylor-rule-style diagnostic."""
    return {
        "ok": True,
        "policy_gap": compute_policy_gap(
            actual_policy_rate=actual_policy_rate,
            inflation_series=inflation_series,
            unemployment_series=unemployment_series,
        ),
    }


@mcp.tool()
def forward_looking_policy_gap(
    actual_policy_rate: list[dict[str, Any]],
    expected_inflation_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]],
    smoothing_rho: float = 0.85,
) -> dict[str, Any]:
    """Compute a forward-looking Taylor-rule gap with interest-rate smoothing."""
    try:
        return {
            "ok": True,
            "policy_gap": compute_forward_looking_policy_gap(
                actual_policy_rate=actual_policy_rate,
                expected_inflation_series=expected_inflation_series,
                unemployment_series=unemployment_series,
                smoothing_rho=smoothing_rho,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def time_varying_neutral_rate_policy_gap(
    actual_policy_rate: list[dict[str, Any]],
    expected_inflation_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]],
    neutral_real_rate_series: list[dict[str, Any]],
    smoothing_rho: float = 0.85,
) -> dict[str, Any]:
    """Compute a forward-looking policy gap using a time-varying neutral real rate."""
    try:
        return {
            "ok": True,
            "policy_gap": compute_time_varying_neutral_rate_policy_gap(
                actual_policy_rate=actual_policy_rate,
                expected_inflation_series=expected_inflation_series,
                unemployment_series=unemployment_series,
                neutral_real_rate_series=neutral_real_rate_series,
                smoothing_rho=smoothing_rho,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def nkpc_pressure_decomposition(
    inflation_series: list[dict[str, Any]],
    expected_inflation_series: list[dict[str, Any]],
    slack_series: list[dict[str, Any]],
    supply_shock_series: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute a reduced-form NKPC proxy decomposition."""
    return {
        "ok": True,
        "decomposition": compute_nkpc_pressure_decomposition(
            inflation_series=inflation_series,
            expected_inflation_series=expected_inflation_series,
            slack_series=slack_series,
            supply_shock_series=supply_shock_series,
        ),
    }


@mcp.tool()
def estimate_nkpc_parameters(
    inflation_series: list[dict[str, Any]],
    expected_inflation_series: list[dict[str, Any]],
    slack_series: list[dict[str, Any]],
    supply_shock_series: list[dict[str, Any]],
    add_intercept: bool = False,
    covariance_type: str = "hac",
    hac_lags: int | None = None,
) -> dict[str, Any]:
    """Estimate reduced-form NKPC parameters with the local OLS engine."""
    try:
        return {
            "ok": True,
            "estimate": compute_estimate_nkpc_parameters(
                inflation_series=inflation_series,
                expected_inflation_series=expected_inflation_series,
                slack_series=slack_series,
                supply_shock_series=supply_shock_series,
                add_intercept=add_intercept,
                covariance_type=covariance_type,
                hac_lags=hac_lags,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def transmission_channel_diagnostics(
    credit_spread_series: list[dict[str, Any]],
    bank_lending_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Summarize RANK and HANK-style monetary-transmission channel proxies."""
    return {
        "ok": True,
        "channels": compute_transmission_channel_diagnostics(
            credit_spread_series=credit_spread_series,
            bank_lending_series=bank_lending_series,
            unemployment_series=unemployment_series,
        ),
    }


@mcp.tool()
def financial_conditions_leading_signal(
    financial_conditions_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]],
    activity_series: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Summarize financial-condition stress as a leading transmission signal."""
    return {
        "ok": True,
        "signal": compute_financial_conditions_leading_signal(
            financial_conditions_series=financial_conditions_series,
            unemployment_series=unemployment_series,
            activity_series=activity_series,
        ),
    }


@mcp.tool()
def communication_market_expectations_gap(
    communication_shock_series: list[dict[str, Any]],
    market_expectation_series: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compare central-bank communication stance with market-implied expectations."""
    return {
        "ok": True,
        "gap": compute_communication_market_expectations_gap(
            communication_shock_series=communication_shock_series,
            market_expectation_series=market_expectation_series,
        ),
    }


@mcp.tool()
def gdp_gdi_discrepancy(
    real_gdp: list[dict[str, Any]],
    real_gdi: list[dict[str, Any]],
    periods_per_year: int = 4,
) -> dict[str, Any]:
    """Compare GDP and GDI growth as a nowcast statistical-discrepancy diagnostic."""
    return {
        "ok": True,
        "discrepancy": compute_gdp_gdi_discrepancy(
            real_gdp=real_gdp,
            real_gdi=real_gdi,
            periods_per_year=periods_per_year,
        ),
    }


@mcp.tool()
def local_projection_design(
    y: list[float],
    shock: list[float],
    controls: list[list[float]] | None = None,
    horizon: int = 1,
) -> dict[str, Any]:
    """Prepare a local-projection regression design for a selected horizon."""
    try:
        return {
            "ok": True,
            "design": build_local_projection_design(
                y=y,
                shock=shock,
                controls=controls,
                horizon=horizon,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def run_iv_2sls(
    y: list[float],
    endogenous_x: list[float],
    instruments: list[Any],
    controls: list[Any] | None = None,
    add_intercept: bool = True,
    covariance_type: str = "hac",
    hac_lags: int | None = None,
    ar_null_beta: float = 0.0,
) -> dict[str, Any]:
    """Run a compact 2SLS regression with first-stage relevance diagnostics."""
    try:
        return {
            "ok": True,
            "model": estimate_iv_2sls(
                y=y,
                endogenous_x=endogenous_x,
                instruments=instruments,
                controls=controls,
                add_intercept=add_intercept,
                covariance_type=covariance_type,
                hac_lags=hac_lags,
                ar_null_beta=ar_null_beta,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def local_projection_iv_irf(
    y: list[float],
    endogenous_shock: list[float],
    instrument: list[float],
    controls: list[list[float]] | None = None,
    horizons: list[int] | None = None,
    covariance_type: str = "hac",
    bootstrap_replications: int = 0,
    bootstrap_block_length: int | None = None,
    bootstrap_seed: int = 12345,
) -> dict[str, Any]:
    """Estimate LP-IV response coefficients using an external shock instrument."""
    try:
        return {
            "ok": True,
            "irf": estimate_local_projection_iv_irf(
                y=y,
                endogenous_shock=endogenous_shock,
                instrument=instrument,
                controls=controls,
                horizons=horizons,
                covariance_type=covariance_type,
                bootstrap_replications=bootstrap_replications,
                bootstrap_block_length=bootstrap_block_length,
                bootstrap_seed=bootstrap_seed,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def structural_nk_dsge_solver(
    beta: float = 0.99,
    sigma: float = 1.0,
    kappa: float = 0.10,
    phi_pi: float = 1.5,
    phi_x: float = 0.5,
    rho_i: float = 0.75,
    shock_size: float = 0.25,
    shock_persistence: float = 0.0,
    horizons: int = 12,
) -> dict[str, Any]:
    """Solve a compact structural New Keynesian DSGE policy-shock IRF."""
    try:
        return {
            "ok": True,
            "solution": solve_structural_nk_dsge(
                beta=beta,
                sigma=sigma,
                kappa=kappa,
                phi_pi=phi_pi,
                phi_x=phi_x,
                rho_i=rho_i,
                shock_size=shock_size,
                shock_persistence=shock_persistence,
                horizons=horizons,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def tvp_svar_stochastic_volatility_diagnostic(
    series: dict[str, list[dict[str, Any]]],
    window: int = 5,
    lag: int = 1,
) -> dict[str, Any]:
    """Estimate rolling VAR parameter and volatility paths as a TVP-SVAR-SV proxy."""
    try:
        return {
            "ok": True,
            "diagnostic": estimate_tvp_svar_stochastic_volatility(
                series=series,
                window=window,
                lag=lag,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def midas_bridge_design(
    low_frequency_y: list[dict[str, Any]],
    high_frequency_x: list[dict[str, Any]],
    high_frequency_per_low: int = 3,
    lags: int = 3,
) -> dict[str, Any]:
    """Prepare a mixed-frequency bridge design for MIDAS-style nowcasting."""
    try:
        return {
            "ok": True,
            "design": build_midas_bridge_design(
                low_frequency_y=low_frequency_y,
                high_frequency_x=high_frequency_x,
                high_frequency_per_low=high_frequency_per_low,
                lags=lags,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def umidas_bridge_estimate(
    low_frequency_y: list[dict[str, Any]],
    high_frequency_x: list[dict[str, Any]],
    high_frequency_per_low: int = 3,
    lags: int = 3,
    covariance_type: str = "hac",
    hac_lags: int | None = None,
    estimator: str = "ols",
    regularization_alpha: float = 1.0,
    almon_degree: int | None = None,
    lasso_iterations: int = 1000,
) -> dict[str, Any]:
    """Estimate a MIDAS bridge with OLS, regularization, or Almon restrictions."""
    try:
        return {
            "ok": True,
            "estimate": estimate_umidas_bridge(
                low_frequency_y=low_frequency_y,
                high_frequency_x=high_frequency_x,
                high_frequency_per_low=high_frequency_per_low,
                lags=lags,
                covariance_type=covariance_type,
                hac_lags=hac_lags,
                estimator=estimator,
                regularization_alpha=regularization_alpha,
                almon_degree=almon_degree,
                lasso_iterations=lasso_iterations,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def compute_yoy(observations: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute year-over-year percent change from level observations."""
    return {"ok": True, "observations": transform_yoy(observations)}


@mcp.tool()
def compute_mom_annualized(
    observations: list[dict[str, Any]],
    periods_per_year: int = 12,
) -> dict[str, Any]:
    """Compute annualized period-over-period percent change."""
    return {
        "ok": True,
        "observations": transform_mom_annualized(
            observations=observations,
            periods_per_year=periods_per_year,
        ),
    }


@mcp.tool()
def compute_moving_average(observations: list[dict[str, Any]], window: int = 3) -> dict[str, Any]:
    """Compute a trailing moving average."""
    return {"ok": True, "observations": moving_average(observations, window=window)}


@mcp.tool()
def compute_z_score(observations: list[dict[str, Any]]) -> dict[str, Any]:
    """Standardize a series to z-scores."""
    return {"ok": True, "observations": standardize(observations)}


@mcp.tool()
def merge_series(series_payloads: list[dict[str, Any]]) -> dict[str, Any]:
    """Merge named series into date-indexed rows."""
    return {"ok": True, "rows": transform_merge_series(series_payloads)}


@mcp.tool()
def run_ols(
    y: list[float],
    x: list[Any],
    add_intercept: bool = True,
    covariance_type: str = "classic",
    hac_lags: int | None = None,
) -> dict[str, Any]:
    """Run a small OLS regression with classic or Newey-West/HAC standard errors."""
    try:
        return {
            "ok": True,
            "model": estimate_ols(
                y=y,
                x=x,
                add_intercept=add_intercept,
                covariance_type=covariance_type,
                hac_lags=hac_lags,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def run_stationarity_test(
    values: list[float] | None = None,
    observations: list[dict[str, Any]] | None = None,
    regression: str = "c",
    autolag: str | None = "AIC",
    maxlag: int | None = None,
) -> dict[str, Any]:
    """Run an ADF unit-root test through optional statsmodels when available."""
    try:
        return {
            "ok": True,
            "stationarity_test": estimate_stationarity_test(
                values=values,
                observations=observations,
                regression=regression,
                autolag=autolag,
                maxlag=maxlag,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def run_panel_fe_ols(
    rows: list[dict[str, Any]],
    y_column: str,
    x_columns: list[str],
    entity_column: str,
    time_column: str,
    add_entity_effects: bool = True,
    add_time_effects: bool = True,
    covariance_type: str = "cluster",
    cluster_column: str | None = None,
) -> dict[str, Any]:
    """Estimate two-way fixed-effects OLS with clustered standard errors."""
    try:
        return {
            "ok": True,
            "model": estimate_panel_fe_ols(
                rows=rows,
                y_column=y_column,
                x_columns=x_columns,
                entity_column=entity_column,
                time_column=time_column,
                add_entity_effects=add_entity_effects,
                add_time_effects=add_time_effects,
                covariance_type=covariance_type,
                cluster_column=cluster_column,
            ),
        }
    except ValueError as exc:
        return _error(str(exc))


@mcp.tool()
def make_line_chart(
    series: dict[str, list[dict[str, Any]]],
    title: str = "Macro Time Series",
    save_as: str | None = None,
) -> dict[str, Any]:
    """Create an SVG line chart. Optionally save it as an artifact."""
    svg = make_line_chart_svg(series=series, title=title)
    result: dict[str, Any] = {"ok": True, "svg": svg}
    if save_as:
        result["artifact"] = write_artifact("charts", save_as, svg)
    return result


@mcp.tool()
def verify_research_run(run_manifest_path: str) -> dict[str, Any]:
    """Verify that a completed run's request and artifact hashes still match."""
    return verify_run_manifest(run_manifest_path)


@mcp.tool()
def save_research_artifact(kind: str, name: str, content: Any) -> dict[str, Any]:
    """Save a memo, data manifest, chart, or trace artifact under outputs/."""
    return {"ok": True, "artifact": write_artifact(kind=kind, name=name, content=content)}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
