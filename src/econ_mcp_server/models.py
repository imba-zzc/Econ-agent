from __future__ import annotations

import math
import random
from datetime import date
from statistics import mean, pstdev
from typing import Any


def valid_values(observations: list[dict[str, Any]]) -> list[tuple[str, float]]:
    rows = []
    for row in observations:
        value = row.get("value")
        if value is not None:
            rows.append((row["date"], float(value)))
    return sorted(rows)


def latest_value(observations: list[dict[str, Any]]) -> float | None:
    rows = valid_values(observations)
    return rows[-1][1] if rows else None


def yoy_last(observations: list[dict[str, Any]]) -> float | None:
    rows = valid_values(observations)
    if len(rows) < 2:
        return None
    latest_date, latest = rows[-1]
    current = date.fromisoformat(latest_date)
    try:
        previous_date = current.replace(year=current.year - 1).isoformat()
    except ValueError:
        previous_date = current.replace(year=current.year - 1, day=28).isoformat()
    previous = dict(rows).get(previous_date)
    if previous is None:
        previous = rows[-2][1]
    if previous == 0:
        return None
    return (latest / previous - 1.0) * 100.0


def z_score_latest(observations: list[dict[str, Any]]) -> float | None:
    rows = [value for _, value in valid_values(observations)]
    if not rows:
        return None
    scale = pstdev(rows)
    if scale == 0:
        return 0.0
    return (rows[-1] - mean(rows)) / scale


def sahm_rule_indicator(unemployment: list[dict[str, Any]], window: int = 3, lookback: int = 12) -> dict[str, Any]:
    """Compute a Sahm-rule-style indicator from unemployment observations."""
    rows = valid_values(unemployment)
    ma_rows = []
    for index in range(window - 1, len(rows)):
        window_rows = rows[index - window + 1 : index + 1]
        ma_rows.append((rows[index][0], mean(value for _, value in window_rows)))

    if len(ma_rows) < lookback + 1:
        return {"date": ma_rows[-1][0] if ma_rows else None, "value": None, "signal": None}

    latest_date, latest_ma = ma_rows[-1]
    comparison_window = [value for _, value in ma_rows[-lookback - 1 : -1]]
    indicator = latest_ma - min(comparison_window)
    return {
        "date": latest_date,
        "value": indicator,
        "threshold": 0.5,
        "signal": indicator >= 0.5,
        "latest_3m_average": latest_ma,
        "prior_12m_min_3m_average": min(comparison_window),
    }


def _z_score_composite(series: dict[str, list[dict[str, Any]]], weights: dict[str, float]) -> dict[str, Any]:
    components = {}
    score = 0.0
    total_weight = 0.0
    for name, observations in series.items():
        value = z_score_latest(observations)
        if value is None:
            continue
        weight = weights.get(name, 1.0)
        components[name] = {"z_score": value, "weight": weight}
        score += value * weight
        total_weight += abs(weight)
    normalized = score / total_weight if total_weight else None
    return {"score": normalized, "components": components}


def _standardized_indicator_panel(
    series: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    dates = sorted({row["date"] for observations in series.values() for row in observations if row.get("date")})
    names = []
    standardized: dict[str, dict[str, float]] = {}
    latest_dates: dict[str, str | None] = {}
    moments: dict[str, dict[str, float]] = {}
    for name, observations in series.items():
        rows = valid_values(observations)
        if len(rows) < 2:
            continue
        values = [value for _, value in rows]
        scale = pstdev(values)
        if math.isclose(scale, 0.0, abs_tol=1e-12):
            continue
        names.append(name)
        location = mean(values)
        moments[name] = {"mean": location, "std": scale}
        latest_dates[name] = rows[-1][0]
        standardized[name] = {date_text: (value - location) / scale for date_text, value in rows}

    rows = []
    for date_text in dates:
        row = {name: standardized[name].get(date_text) for name in names}
        if any(value is not None for value in row.values()):
            rows.append({"date": date_text, "values": row})
    return {"dates": [row["date"] for row in rows], "names": names, "rows": rows, "latest_dates": latest_dates, "moments": moments}


def _pca_loadings(panel: dict[str, Any], weights: dict[str, float]) -> dict[str, float]:
    names = panel["names"]
    if not names:
        return {}
    try:
        import numpy as np

        matrix = []
        for row in panel["rows"]:
            matrix.append([row["values"].get(name) or 0.0 for name in names])
        if len(matrix) < 2:
            raise ValueError("not enough rows")
        _u, _s, vt = np.linalg.svd(np.asarray(matrix, dtype=np.float64), full_matrices=False)
        raw = [float(value) for value in vt[0]]
    except Exception:
        raw = [float(weights.get(name, 1.0)) for name in names]
    norm = sum(value * value for value in raw) ** 0.5
    if math.isclose(norm, 0.0, abs_tol=1e-12):
        raw = [1.0 for _ in names]
        norm = len(names) ** 0.5
    loadings = {name: raw[index] / norm for index, name in enumerate(names)}
    weighted_direction = sum(loadings[name] * weights.get(name, 1.0) for name in names)
    if weighted_direction < 0:
        loadings = {name: -value for name, value in loadings.items()}
    return loadings


def dynamic_factor_nowcast(
    series: dict[str, list[dict[str, Any]]],
    weights: dict[str, float] | None = None,
    transition_phi: float = 0.85,
    state_noise: float = 0.20,
    observation_noise: float = 0.50,
) -> dict[str, Any]:
    """Estimate a lightweight one-factor nowcast with ragged-edge Kalman filtering."""
    weights = weights or {}
    if not 0 <= abs(transition_phi) < 1:
        raise ValueError("transition_phi must have absolute value below 1.")
    if state_noise <= 0 or observation_noise <= 0:
        raise ValueError("state_noise and observation_noise must be positive.")

    panel = _standardized_indicator_panel(series)
    names = panel["names"]
    if len(names) < 2 or len(panel["rows"]) < 3:
        return {
            "status": "unavailable",
            "model_family": "dynamic_factor_model_nowcast",
            "reason": "At least two indicators and three dated observations are required.",
            "panel": panel,
        }

    loadings = _pca_loadings(panel, weights)
    factor = 0.0
    variance = 1.0
    path = []
    for row in panel["rows"]:
        factor = transition_phi * factor
        variance = transition_phi * transition_phi * variance + state_noise
        observed_count = 0
        for name in names:
            value = row["values"].get(name)
            loading = loadings.get(name, 0.0)
            if value is None or math.isclose(loading, 0.0, abs_tol=1e-12):
                continue
            innovation_variance = loading * loading * variance + observation_noise
            gain = variance * loading / innovation_variance
            factor = factor + gain * (value - loading * factor)
            variance = max(1e-12, (1.0 - gain * loading) * variance)
            observed_count += 1
        path.append(
            {
                "date": row["date"],
                "factor": factor,
                "variance": variance,
                "observed_indicators": observed_count,
                "missing_indicators": len(names) - observed_count,
            }
        )

    return {
        "status": "estimated",
        "model_family": "dynamic_factor_model_nowcast",
        "method": "one_factor_pca_loadings_scalar_kalman_filter",
        "score": path[-1]["factor"],
        "latest": path[-1],
        "loadings": loadings,
        "factor_path": path,
        "ragged_edge": {
            "latest_indicator_dates": panel["latest_dates"],
            "handles_missing_releases": True,
        },
        "standardization": panel["moments"],
        "parameters": {
            "transition_phi": transition_phi,
            "state_noise": state_noise,
            "observation_noise": observation_noise,
        },
        "interpretation": (
            "The latent factor is a standardized common activity signal. The "
            "Kalman filter updates on whichever indicators have been released, "
            "so ragged edges do not need to be filled with stale values."
        ),
    }


def composite_activity_score(
    series: dict[str, list[dict[str, Any]]],
    weights: dict[str, float],
    method: str = "dynamic_factor",
) -> dict[str, Any]:
    """Compute a nowcast-style activity score with DFM and z-score fallback."""
    z_score_result = _z_score_composite(series, weights)
    factor_result = dynamic_factor_nowcast(series, weights=weights)
    use_factor = method in {"dynamic_factor", "dfm", "kalman"} and factor_result["status"] == "estimated"
    return {
        "score": factor_result["score"] if use_factor else z_score_result["score"],
        "components": z_score_result["components"],
        "method": "dynamic_factor_model" if use_factor else "z_score_composite",
        "z_score_composite": z_score_result,
        "dynamic_factor_model": factor_result,
    }


def taylor_rule_rate(
    inflation: float,
    unemployment: float,
    inflation_target: float = 2.0,
    neutral_real_rate: float = 0.5,
    natural_unemployment_rate: float = 4.2,
    inflation_weight: float = 0.5,
    slack_weight: float = 1.0,
) -> float:
    """A Taylor-rule-style diagnostic using unemployment as a slack proxy."""
    unemployment_gap = natural_unemployment_rate - unemployment
    return (
        neutral_real_rate
        + inflation
        + inflation_weight * (inflation - inflation_target)
        + slack_weight * unemployment_gap
    )


def policy_gap(
    actual_policy_rate: list[dict[str, Any]],
    inflation_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]],
) -> dict[str, Any]:
    actual = latest_value(actual_policy_rate)
    inflation = yoy_last(inflation_series)
    unemployment = latest_value(unemployment_series)
    if actual is None or inflation is None or unemployment is None:
        return {"actual_rate": actual, "rule_rate": None, "gap": None}
    rule_rate = taylor_rule_rate(inflation=inflation, unemployment=unemployment)
    return {"actual_rate": actual, "rule_rate": rule_rate, "gap": actual - rule_rate}


def forward_looking_policy_gap(
    actual_policy_rate: list[dict[str, Any]],
    expected_inflation_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]],
    smoothing_rho: float = 0.85,
    inflation_target: float = 2.0,
    neutral_real_rate: float = 0.5,
    natural_unemployment_rate: float = 4.2,
    inflation_weight: float = 0.5,
    slack_weight: float = 1.0,
) -> dict[str, Any]:
    """Forward-looking Taylor-rule diagnostic with policy-rate smoothing."""
    if not 0 <= smoothing_rho < 1:
        raise ValueError("smoothing_rho must be in [0, 1).")
    policy_rows = valid_values(actual_policy_rate)
    actual = policy_rows[-1][1] if policy_rows else None
    previous_policy_rate = policy_rows[-2][1] if len(policy_rows) >= 2 else actual
    expected_inflation = latest_value(expected_inflation_series)
    unemployment = latest_value(unemployment_series)
    if actual is None or previous_policy_rate is None or expected_inflation is None or unemployment is None:
        return {
            "actual_rate": actual,
            "previous_policy_rate": previous_policy_rate,
            "expected_inflation": expected_inflation,
            "target_rule_rate": None,
            "smoothed_rule_rate": None,
            "target_gap": None,
            "smoothed_gap": None,
        }

    target_rule_rate = taylor_rule_rate(
        inflation=expected_inflation,
        unemployment=unemployment,
        inflation_target=inflation_target,
        neutral_real_rate=neutral_real_rate,
        natural_unemployment_rate=natural_unemployment_rate,
        inflation_weight=inflation_weight,
        slack_weight=slack_weight,
    )
    smoothed_rule_rate = smoothing_rho * previous_policy_rate + (1.0 - smoothing_rho) * target_rule_rate
    return {
        "actual_rate": actual,
        "previous_policy_rate": previous_policy_rate,
        "expected_inflation": expected_inflation,
        "unemployment": unemployment,
        "smoothing_rho": smoothing_rho,
        "target_rule_rate": target_rule_rate,
        "smoothed_rule_rate": smoothed_rule_rate,
        "target_gap": actual - target_rule_rate,
        "smoothed_gap": actual - smoothed_rule_rate,
        "rule_equation": "i_t = rho * i_(t-1) + (1-rho) * i_target",
        "interpretation": (
            "The target rule uses expected inflation; the smoothed rule dampens "
            "the policy-rate adjustment to reflect central-bank inertia."
        ),
    }


def time_varying_neutral_rate_policy_gap(
    actual_policy_rate: list[dict[str, Any]],
    expected_inflation_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]],
    neutral_real_rate_series: list[dict[str, Any]],
    smoothing_rho: float = 0.85,
    inflation_target: float = 2.0,
    natural_unemployment_rate: float = 4.2,
    inflation_weight: float = 0.5,
    slack_weight: float = 1.0,
) -> dict[str, Any]:
    """Forward-looking policy-rule diagnostic with a time-varying r-star input."""
    if not 0 <= smoothing_rho < 1:
        raise ValueError("smoothing_rho must be in [0, 1).")
    policy_rows = valid_values(actual_policy_rate)
    actual = policy_rows[-1][1] if policy_rows else None
    previous_policy_rate = policy_rows[-2][1] if len(policy_rows) >= 2 else actual
    expected_inflation = latest_value(expected_inflation_series)
    unemployment = latest_value(unemployment_series)
    neutral_real_rate = latest_value(neutral_real_rate_series)
    if (
        actual is None
        or previous_policy_rate is None
        or expected_inflation is None
        or unemployment is None
        or neutral_real_rate is None
    ):
        return {
            "actual_rate": actual,
            "previous_policy_rate": previous_policy_rate,
            "expected_inflation": expected_inflation,
            "neutral_real_rate": neutral_real_rate,
            "target_rule_rate": None,
            "smoothed_rule_rate": None,
            "target_gap": None,
            "smoothed_gap": None,
        }

    target_rule_rate = taylor_rule_rate(
        inflation=expected_inflation,
        unemployment=unemployment,
        inflation_target=inflation_target,
        neutral_real_rate=neutral_real_rate,
        natural_unemployment_rate=natural_unemployment_rate,
        inflation_weight=inflation_weight,
        slack_weight=slack_weight,
    )
    smoothed_rule_rate = smoothing_rho * previous_policy_rate + (1.0 - smoothing_rho) * target_rule_rate
    ex_ante_real_rate_gap = actual - expected_inflation - neutral_real_rate
    return {
        "model_family": "time_varying_neutral_rate_policy_rule",
        "actual_rate": actual,
        "previous_policy_rate": previous_policy_rate,
        "expected_inflation": expected_inflation,
        "unemployment": unemployment,
        "neutral_real_rate": neutral_real_rate,
        "smoothing_rho": smoothing_rho,
        "target_rule_rate": target_rule_rate,
        "smoothed_rule_rate": smoothed_rule_rate,
        "target_gap": actual - target_rule_rate,
        "smoothed_gap": actual - smoothed_rule_rate,
        "ex_ante_real_rate_gap_vs_rstar": ex_ante_real_rate_gap,
        "rule_equation": "i_t = rho * i_(t-1) + (1-rho) * [r*_t + pi^e_t + phi_pi(pi^e_t-pi*) + phi_u(u*_t-u_t)]",
        "interpretation": (
            "Replacing a constant neutral real rate with a time-varying r-star "
            "separates restrictive policy from structural changes in the "
            "neutral-rate benchmark."
        ),
    }


def nkpc_pressure_decomposition(
    inflation_series: list[dict[str, Any]],
    expected_inflation_series: list[dict[str, Any]],
    slack_series: list[dict[str, Any]],
    supply_shock_series: list[dict[str, Any]],
    beta: float = 0.65,
    kappa: float = 0.25,
    theta: float = 0.35,
    natural_unemployment_rate: float = 4.2,
) -> dict[str, Any]:
    """Reduced-form NKPC pressure diagnostic using expectation and supply proxies."""
    inflation = yoy_last(inflation_series)
    expected_inflation = latest_value(expected_inflation_series)
    unemployment = latest_value(slack_series)
    supply_pressure_z = z_score_latest(supply_shock_series)
    if (
        inflation is None
        or expected_inflation is None
        or unemployment is None
        or supply_pressure_z is None
    ):
        return {
            "inflation": inflation,
            "expected_inflation": expected_inflation,
            "marginal_cost_proxy": None,
            "supply_pressure_z": supply_pressure_z,
            "nkpc_pressure": None,
        }

    marginal_cost_proxy = natural_unemployment_rate - unemployment
    expectation_component = beta * expected_inflation
    marginal_cost_component = kappa * marginal_cost_proxy
    supply_component = theta * supply_pressure_z
    nkpc_pressure = expectation_component + marginal_cost_component + supply_component
    residual = inflation - nkpc_pressure
    return {
        "model_family": "reduced_form_nkpc_proxy",
        "equation": "pi_t = beta E_t[pi_(t+1)] + kappa mc_t + theta supply_t + residual_t",
        "inflation": inflation,
        "expected_inflation": expected_inflation,
        "unemployment": unemployment,
        "natural_unemployment_rate": natural_unemployment_rate,
        "marginal_cost_proxy": marginal_cost_proxy,
        "supply_pressure_z": supply_pressure_z,
        "coefficients": {"beta": beta, "kappa": kappa, "theta": theta},
        "components": {
            "expectations": expectation_component,
            "marginal_cost": marginal_cost_component,
            "supply_shock": supply_component,
        },
        "nkpc_pressure": nkpc_pressure,
        "residual": residual,
        "interpretation": (
            "This is a disciplined NKPC-style proxy decomposition, not a "
            "structural NKPC estimate. It separates expectations, slack, and "
            "supply-pressure proxies before making inflation narratives."
        ),
    }


def estimate_nkpc_parameters(
    inflation_series: list[dict[str, Any]],
    expected_inflation_series: list[dict[str, Any]],
    slack_series: list[dict[str, Any]],
    supply_shock_series: list[dict[str, Any]],
    natural_unemployment_rate: float = 4.2,
    add_intercept: bool = False,
    covariance_type: str = "hac",
    hac_lags: int | None = None,
) -> dict[str, Any]:
    """Estimate reduced-form NKPC coefficients with the local OLS engine."""
    from .transforms import compute_yoy, run_ols, standardize

    inflation_yoy = compute_yoy(inflation_series)
    inflation_lookup = {
        row["date"]: row["value"]
        for row in inflation_yoy
        if row.get("value") is not None
    }
    expectations_lookup = dict(valid_values(expected_inflation_series))
    slack_lookup = dict(valid_values(slack_series))
    supply_z_lookup = {
        row["date"]: row["value"]
        for row in standardize(supply_shock_series)
        if row.get("value") is not None
    }
    common_dates = sorted(
        set(inflation_lookup)
        & set(expectations_lookup)
        & set(slack_lookup)
        & set(supply_z_lookup)
    )
    rows = []
    y_values = []
    x_values = []
    for current_date in common_dates:
        marginal_cost_proxy = natural_unemployment_rate - slack_lookup[current_date]
        row = {
            "date": current_date,
            "inflation": inflation_lookup[current_date],
            "expected_inflation": expectations_lookup[current_date],
            "marginal_cost_proxy": marginal_cost_proxy,
            "supply_pressure_z": supply_z_lookup[current_date],
        }
        rows.append(row)
        y_values.append(row["inflation"])
        x_values.append(
            [
                row["expected_inflation"],
                row["marginal_cost_proxy"],
                row["supply_pressure_z"],
            ]
        )

    min_required = 5 if add_intercept else 4
    if len(rows) < min_required:
        return {
            "model_family": "estimated_reduced_form_nkpc",
            "status": "insufficient_data",
            "nobs": len(rows),
            "required_observations": min_required,
            "rows": rows,
            "interpretation": (
                "Parameter estimation requires enough aligned observations for "
                "inflation, expectations, slack, and supply-pressure proxies."
            ),
        }

    model = run_ols(
        y=y_values,
        x=x_values,
        add_intercept=add_intercept,
        covariance_type=covariance_type,
        hac_lags=hac_lags,
    )
    coefficients = model["coefficients"]
    parameter_estimates = {
        "beta_expectations": coefficients["x1"],
        "kappa_slack": coefficients["x2"],
        "theta_supply": coefficients["x3"],
    }
    if add_intercept:
        parameter_estimates["intercept"] = coefficients["intercept"]
    beta = parameter_estimates["beta_expectations"]
    return {
        "model_family": "estimated_reduced_form_nkpc",
        "status": "estimated",
        "equation": "pi_t = beta E_t[pi_(t+1)] + kappa mc_t + theta supply_t + epsilon_t",
        "nobs": len(rows),
        "aligned_dates": common_dates,
        "rows": rows,
        "parameter_estimates": parameter_estimates,
        "model": model,
        "flat_phillips_curve_signal": abs(parameter_estimates["kappa_slack"]) < 0.1,
        "expectations_coefficient_gap_from_unit": None if beta is None else beta - 1.0,
        "interpretation": (
            "This OLS layer estimates reduced-form NKPC coefficients in the "
            "available sample. It is a parameter-estimation diagnostic, not a "
            "structural NKPC without stronger expectation, slack, and shock "
            "identification."
        ),
    }


def transmission_channel_diagnostics(
    credit_spread_series: list[dict[str, Any]],
    bank_lending_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Classify monetary-transmission channel evidence using credit and lending proxies."""
    credit_spread = latest_value(credit_spread_series)
    credit_spread_z = z_score_latest(credit_spread_series)
    lending_growth = yoy_last(bank_lending_series)
    unemployment = latest_value(unemployment_series or []) if unemployment_series else None
    financial_accelerator_signal = credit_spread_z is not None and credit_spread_z > 0.5
    household_liquidity_signal = lending_growth is not None and lending_growth < 2.0
    return {
        "model_family": "rank_hank_channel_diagnostic",
        "rank_channel": {
            "label": "intertemporal substitution channel",
            "proxy": "policy-rate shock and real-rate movement",
            "interpretation": "RANK emphasizes substitution through the real interest rate.",
        },
        "hank_channels": {
            "income_redistribution": {
                "proxy": "unemployment and household cash-flow exposure",
                "latest_unemployment": unemployment,
            },
            "financial_accelerator": {
                "proxy": "Baa corporate spread over 10-year Treasury",
                "latest_credit_spread": credit_spread,
                "credit_spread_z": credit_spread_z,
                "signal": financial_accelerator_signal,
            },
            "liquidity_constraint": {
                "proxy": "bank loan growth",
                "latest_lending_growth_yoy": lending_growth,
                "signal": household_liquidity_signal,
            },
        },
        "interpretation": (
            "If credit spreads rise or lending growth weakens around tightening, "
            "the report should discuss HANK-style redistribution, balance-sheet, "
            "and liquidity channels in addition to the RANK intertemporal channel."
        ),
    }


def financial_conditions_leading_signal(
    financial_conditions_series: list[dict[str, Any]],
    unemployment_series: list[dict[str, Any]],
    activity_series: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Summarize whether financial conditions are leading real activity stress."""
    fci_rows = valid_values(financial_conditions_series)
    latest_fci = fci_rows[-1][1] if fci_rows else None
    previous_fci = fci_rows[-2][1] if len(fci_rows) >= 2 else None
    fci_z = z_score_latest(financial_conditions_series)
    unemployment = latest_value(unemployment_series)
    activity_z = z_score_latest(activity_series or []) if activity_series else None
    tightening_change = (
        latest_fci - previous_fci
        if latest_fci is not None and previous_fci is not None
        else None
    )
    leading_stress_signal = (
        (fci_z is not None and fci_z > 0.5)
        or (tightening_change is not None and tightening_change > 0.15)
    )
    return {
        "model_family": "financial_conditions_leading_signal",
        "latest_financial_conditions": latest_fci,
        "previous_financial_conditions": previous_fci,
        "financial_conditions_z": fci_z,
        "financial_conditions_change": tightening_change,
        "latest_unemployment": unemployment,
        "activity_z": activity_z,
        "leading_stress_signal": leading_stress_signal,
        "interpretation": (
            "Positive or rising financial-conditions readings can precede real "
            "activity deterioration. This diagnostic is intended to flag "
            "transmission lags rather than produce a recession forecast."
        ),
    }


def communication_market_expectations_gap(
    communication_shock_series: list[dict[str, Any]],
    market_expectation_series: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compare central-bank communication stance with market-implied expectations."""
    communication_rows = valid_values(communication_shock_series)
    market_rows = valid_values(market_expectation_series)
    market_lookup = dict(market_rows)
    rows = []
    previous_market_value = None
    for current_date, communication_value in communication_rows:
        market_value = market_lookup.get(current_date)
        if market_value is None:
            continue
        market_change = None if previous_market_value is None else market_value - previous_market_value
        previous_market_value = market_value
        if market_change is None:
            continue
        rows.append(
            {
                "date": current_date,
                "communication_index": communication_value,
                "market_expectation_value": market_value,
                "market_expectation_change": market_change,
            }
        )

    if not rows:
        return {
            "model_family": "communication_market_expectations_gap",
            "status": "insufficient_overlap",
            "rows": [],
            "latest": None,
        }

    communication_values = [row["communication_index"] for row in rows]
    market_changes = [row["market_expectation_change"] for row in rows]
    communication_center = mean(communication_values)
    market_center = mean(market_changes)
    communication_scale = pstdev(communication_values) or 1.0
    market_scale = pstdev(market_changes) or 1.0
    covariance = mean(
        (communication - communication_center) * (market - market_center)
        for communication, market in zip(communication_values, market_changes)
    )
    correlation = (
        covariance / (communication_scale * market_scale)
        if len(rows) >= 2
        else None
    )
    for row in rows:
        row["communication_z"] = (row["communication_index"] - communication_center) / communication_scale
        row["market_expectation_change_z"] = (row["market_expectation_change"] - market_center) / market_scale
        row["communication_minus_market_z"] = row["communication_z"] - row["market_expectation_change_z"]

    latest = rows[-1]
    return {
        "model_family": "communication_market_expectations_gap",
        "status": "estimated",
        "rows": rows,
        "latest": latest,
        "correlation": correlation,
        "interpretation": (
            "A positive communication-minus-market gap means official language "
            "is more hawkish than recent market-pricing changes; a negative gap "
            "means markets moved more hawkishly than the communication index."
        ),
    }


def gdp_gdi_discrepancy(
    real_gdp: list[dict[str, Any]],
    real_gdi: list[dict[str, Any]],
    periods_per_year: int = 4,
) -> dict[str, Any]:
    """Compare GDP and GDI growth as a statistical-discrepancy nowcast diagnostic."""
    def _growth(rows: list[tuple[str, float]]) -> list[tuple[str, float]]:
        output = []
        for index in range(1, len(rows)):
            current_date, current_value = rows[index]
            _, previous_value = rows[index - 1]
            if previous_value == 0:
                continue
            growth = ((current_value / previous_value) ** periods_per_year - 1.0) * 100.0
            output.append((current_date, growth))
        return output

    gdp_rows = valid_values(real_gdp)
    gdi_rows = valid_values(real_gdi)
    gdp_growth = _growth(gdp_rows)
    gdi_growth = _growth(gdi_rows)
    gdp_lookup = dict(gdp_growth)
    gdi_lookup = dict(gdi_growth)
    common_dates = sorted(set(gdp_lookup) & set(gdi_lookup))
    if not common_dates:
        return {"common_dates": [], "latest": None, "average_discrepancy": None}
    discrepancy_rows = [
        {
            "date": current_date,
            "gdp_growth": gdp_lookup[current_date],
            "gdi_growth": gdi_lookup[current_date],
            "gdp_minus_gdi": gdp_lookup[current_date] - gdi_lookup[current_date],
        }
        for current_date in common_dates
    ]
    latest = discrepancy_rows[-1]
    average_discrepancy = mean(row["gdp_minus_gdi"] for row in discrepancy_rows)
    return {
        "model_family": "gdp_gdi_statistical_discrepancy",
        "common_dates": common_dates,
        "rows": discrepancy_rows,
        "latest": latest,
        "average_discrepancy": average_discrepancy,
        "interpretation": (
            "GDP and GDI are theoretically equivalent but measured from different "
            "sides of the accounts. A wide GDP-GDI gap is a nowcast warning about "
            "statistical discrepancy and the difference between production-side "
            "and income-side signals."
        ),
    }


def local_projection_design(
    y: list[float],
    shock: list[float],
    controls: list[list[float]] | None = None,
    horizon: int = 1,
) -> dict[str, Any]:
    """Prepare a local-projection regression design for a given horizon."""
    if len(y) != len(shock):
        raise ValueError("y and shock must have the same length.")
    controls = controls or [[] for _ in y]
    if len(controls) != len(y):
        raise ValueError("controls must align with y.")
    rows = []
    target = []
    for index in range(len(y) - horizon):
        rows.append([shock[index]] + list(controls[index]))
        target.append(y[index + horizon])
    return {"horizon": horizon, "x": rows, "y": target}


def midas_bridge_design(
    low_frequency_y: list[dict[str, Any]],
    high_frequency_x: list[dict[str, Any]],
    high_frequency_per_low: int = 3,
    lags: int = 3,
) -> dict[str, Any]:
    """Build a compact mixed-frequency bridge design matrix.

    The design is intentionally estimator-agnostic: it aligns ordered
    high-frequency observations to lower-frequency targets and exposes recent
    high-frequency lags that can be passed to OLS, regularized regression, or a
    MIDAS lag-polynomial estimator.
    """
    if high_frequency_per_low <= 0:
        raise ValueError("high_frequency_per_low must be positive.")
    if lags <= 0:
        raise ValueError("lags must be positive.")

    low_rows = valid_values(low_frequency_y)
    high_rows = valid_values(high_frequency_x)
    x_rows = []
    y_values = []
    row_metadata = []

    for low_index, (low_date, low_value) in enumerate(low_rows):
        high_end = (low_index + 1) * high_frequency_per_low
        if high_end > len(high_rows):
            break
        high_start = high_end - lags
        if high_start < 0:
            continue

        lag_window = high_rows[high_start:high_end]
        # x_lag_0 is the most recent high-frequency observation available for
        # the lower-frequency target period.
        x_rows.append([value for _, value in reversed(lag_window)])
        y_values.append(low_value)
        row_metadata.append(
            {
                "target_date": low_date,
                "high_frequency_window_start": lag_window[0][0],
                "high_frequency_window_end": lag_window[-1][0],
            }
        )

    return {
        "status": "scaffold",
        "model_family": "MIDAS / mixed-frequency bridge",
        "high_frequency_per_low": high_frequency_per_low,
        "lags": lags,
        "columns": [f"x_lag_{index}" for index in range(lags)],
        "x": x_rows,
        "y": y_values,
        "rows": row_metadata,
        "notes": [
            "This prepares a bridge-regression design; it does not estimate MIDAS lag-polynomial weights.",
            "Use pseudo-out-of-sample validation before treating the design as a forecasting model.",
        ],
    }


def _linear_prediction_model(
    y: list[float],
    x: list[list[float]],
    coefficients: list[float],
    names: list[str],
    estimator: str,
) -> dict[str, Any]:
    design = [[1.0] + row for row in x]
    fitted = [sum(value * coef for value, coef in zip(row, coefficients)) for row in design]
    residuals = [actual - predicted for actual, predicted in zip(y, fitted)]
    y_mean = mean(y)
    sse = sum(residual * residual for residual in residuals)
    tss = sum((value - y_mean) ** 2 for value in y)
    r_squared = 1.0 - sse / tss if not math.isclose(tss, 0.0, abs_tol=1e-12) else None
    return {
        "estimator": estimator,
        "nobs": len(y),
        "coefficients": {name: coefficients[index] for index, name in enumerate(names)},
        "fitted": fitted,
        "residuals": residuals,
        "sse": sse,
        "r_squared": r_squared,
        "standard_errors": {name: None for name in names},
        "covariance_type": "regularized_no_closed_form_se",
    }


def _ridge_coefficients(y: list[float], x: list[list[float]], alpha: float) -> list[float]:
    if alpha < 0:
        raise ValueError("regularization_alpha must be nonnegative.")
    design = [[1.0] + row for row in x]
    k = len(design[0])
    xtx = [[0.0 for _ in range(k)] for _ in range(k)]
    xty = [0.0 for _ in range(k)]
    for row, y_value in zip(design, y):
        for i in range(k):
            xty[i] += row[i] * y_value
            for j in range(k):
                xtx[i][j] += row[i] * row[j]
    for index in range(1, k):
        xtx[index][index] += alpha
    return _solve_model_linear_system(xtx, xty)


def _soft_threshold(value: float, penalty: float) -> float:
    if value > penalty:
        return value - penalty
    if value < -penalty:
        return value + penalty
    return 0.0


def _lasso_coefficients(
    y: list[float],
    x: list[list[float]],
    alpha: float,
    max_iter: int,
    tolerance: float,
) -> list[float]:
    if alpha < 0:
        raise ValueError("regularization_alpha must be nonnegative.")
    if max_iter <= 0:
        raise ValueError("lasso_iterations must be positive.")
    nobs = len(y)
    k = len(x[0])
    x_means = [mean(row[col] for row in x) for col in range(k)]
    x_scales = []
    centered = []
    for row in x:
        centered.append([row[col] - x_means[col] for col in range(k)])
    for col in range(k):
        scale = (sum(row[col] * row[col] for row in centered) / max(1, nobs)) ** 0.5
        x_scales.append(scale if scale > 1e-12 else 1.0)
    standardized = [[row[col] / x_scales[col] for col in range(k)] for row in centered]
    y_mean = mean(y)
    y_centered = [value - y_mean for value in y]
    beta = [0.0 for _ in range(k)]
    for _ in range(max_iter):
        max_change = 0.0
        for col in range(k):
            partial = []
            for row_index in range(nobs):
                fitted_without_col = sum(
                    standardized[row_index][other] * beta[other]
                    for other in range(k)
                    if other != col
                )
                partial.append(y_centered[row_index] - fitted_without_col)
            numerator = sum(standardized[row][col] * partial[row] for row in range(nobs))
            denominator = sum(standardized[row][col] ** 2 for row in range(nobs))
            if math.isclose(denominator, 0.0, abs_tol=1e-12):
                continue
            new_value = _soft_threshold(numerator, alpha) / denominator
            max_change = max(max_change, abs(new_value - beta[col]))
            beta[col] = new_value
        if max_change < tolerance:
            break
    original_beta = [beta[col] / x_scales[col] for col in range(k)]
    intercept = y_mean - sum(original_beta[col] * x_means[col] for col in range(k))
    return [intercept] + original_beta


def _almon_basis(x: list[list[float]], degree: int) -> tuple[list[list[float]], list[str]]:
    if degree < 0:
        raise ValueError("almon_degree must be nonnegative.")
    basis = []
    for row in x:
        transformed = []
        denominator = max(1, len(row) - 1)
        scaled_lags = [lag / denominator for lag in range(len(row))]
        for power in range(degree + 1):
            transformed.append(sum(value * (scaled_lags[index] ** power) for index, value in enumerate(row)))
        basis.append(transformed)
    return basis, [f"almon_theta_{power}" for power in range(degree + 1)]


def _almon_lag_coefficients(theta: dict[str, float], lags: int, degree: int) -> dict[str, float]:
    denominator = max(1, lags - 1)
    output = {}
    for lag in range(lags):
        scaled_lag = lag / denominator
        output[f"x_lag_{lag}"] = sum(
            theta[f"almon_theta_{power}"] * (scaled_lag ** power)
            for power in range(degree + 1)
        )
    return output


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
    tolerance: float = 1e-8,
) -> dict[str, Any]:
    """Estimate a MIDAS bridge with OLS, shrinkage, or Almon lag restrictions."""
    from .transforms import run_ols

    design = midas_bridge_design(
        low_frequency_y=low_frequency_y,
        high_frequency_x=high_frequency_x,
        high_frequency_per_low=high_frequency_per_low,
        lags=lags,
    )
    estimator_key = estimator.lower().replace("-", "_")
    requested_almon_degree = 2 if almon_degree is None else almon_degree
    if estimator_key in {"ols", "ols_unrestricted"} and len(design["y"]) <= lags + 1:
        raise ValueError("Unrestricted OLS U-MIDAS needs more low-frequency observations than regressors.")
    if estimator_key in {"almon", "restricted_almon"} and len(design["y"]) <= requested_almon_degree + 2:
        raise ValueError("Restricted Almon MIDAS needs more observations than polynomial parameters.")
    if estimator_key in {"ridge", "lasso"} and len(design["y"]) < 2:
        raise ValueError("Regularized MIDAS needs at least two low-frequency observations.")

    restriction = None
    if almon_degree is not None or estimator_key in {"almon", "restricted_almon"}:
        degree = requested_almon_degree
        restricted_x, theta_names = _almon_basis(design["x"], degree=degree)
        restricted_model = run_ols(
            y=design["y"],
            x=restricted_x,
            add_intercept=True,
            covariance_type=covariance_type,
            hac_lags=hac_lags,
        )
        theta = {
            name: restricted_model["coefficients"][f"x{index + 1}"]
            for index, name in enumerate(theta_names)
        }
        lag_coefficients = _almon_lag_coefficients(theta, lags=lags, degree=degree)
        model = restricted_model
        estimator_label = "restricted_almon_polynomial"
        restriction = {
            "type": "almon_polynomial",
            "degree": degree,
            "free_parameters": degree + 1,
            "theta": theta,
        }
    elif estimator_key == "ridge":
        names = ["intercept", *design["columns"]]
        coefficients = _ridge_coefficients(design["y"], design["x"], alpha=regularization_alpha)
        model = _linear_prediction_model(
            y=design["y"],
            x=design["x"],
            coefficients=coefficients,
            names=names,
            estimator="ridge",
        )
        lag_coefficients = {column: model["coefficients"][column] for column in design["columns"]}
        estimator_label = "ridge"
    elif estimator_key == "lasso":
        names = ["intercept", *design["columns"]]
        coefficients = _lasso_coefficients(
            y=design["y"],
            x=design["x"],
            alpha=regularization_alpha,
            max_iter=lasso_iterations,
            tolerance=tolerance,
        )
        model = _linear_prediction_model(
            y=design["y"],
            x=design["x"],
            coefficients=coefficients,
            names=names,
            estimator="lasso",
        )
        lag_coefficients = {column: model["coefficients"][column] for column in design["columns"]}
        estimator_label = "lasso"
    else:
        model = run_ols(
            y=design["y"],
            x=design["x"],
            add_intercept=True,
            covariance_type=covariance_type,
            hac_lags=hac_lags,
        )
        lag_coefficients = {
            column: model["coefficients"][f"x{index + 1}"]
            for index, column in enumerate(design["columns"])
        }
        estimator_label = "ols_unrestricted"
    return {
        "status": "implemented",
        "model_family": "U-MIDAS / unrestricted mixed-frequency bridge",
        "estimator": estimator_label,
        "design": design,
        "model": model,
        "lag_coefficients": lag_coefficients,
        "regularization": {
            "enabled": estimator_key in {"ridge", "lasso"},
            "alpha": regularization_alpha if estimator_key in {"ridge", "lasso"} else None,
        },
        "restriction": restriction,
        "notes": [
            "U-MIDAS estimates one coefficient per high-frequency lag unless a restriction is requested.",
            "Ridge/Lasso shrink lag coefficients to reduce overfitting in long lag windows.",
            "Almon restrictions map many lag coefficients onto a low-degree polynomial.",
            "Use rolling or pseudo-out-of-sample validation before interpreting forecast skill.",
        ],
    }


def _percentile(values: list[float], probability: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[int(position)]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def _moving_block_indices(length: int, block_length: int, rng: random.Random) -> list[int]:
    indices: list[int] = []
    while len(indices) < length:
        start = rng.randrange(length)
        for offset in range(block_length):
            indices.append((start + offset) % length)
            if len(indices) == length:
                break
    return indices


def _moving_block_bootstrap_joint_bands(
    y: list[float],
    endogenous_shock: list[float],
    instrument: list[float],
    controls: list[list[float]],
    horizons: list[int],
    covariance_type: str,
    point_results: list[dict[str, Any]],
    replications: int,
    block_length: int | None,
    seed: int,
) -> dict[str, Any]:
    if replications <= 0:
        return {"status": "not_requested"}
    length = len(y)
    if length < 4:
        return {"status": "unavailable", "reason": "at least four observations are required"}
    effective_block_length = block_length or max(2, int(math.sqrt(length)))
    point_by_horizon = {row["horizon"]: row["beta_iv"] for row in point_results}
    rng = random.Random(seed)
    successful = 0
    max_deviations: list[float] = []
    marginal_samples: dict[int, list[float]] = {horizon: [] for horizon in horizons}

    for _ in range(replications):
        indices = _moving_block_indices(length, effective_block_length, rng)
        y_b = [y[index] for index in indices]
        shock_b = [endogenous_shock[index] for index in indices]
        instrument_b = [instrument[index] for index in indices]
        controls_b = [controls[index] for index in indices]
        try:
            bootstrap_result = local_projection_iv_irf(
                y=y_b,
                endogenous_shock=shock_b,
                instrument=instrument_b,
                controls=controls_b,
                horizons=horizons,
                covariance_type=covariance_type,
                bootstrap_replications=0,
            )
        except ValueError:
            continue
        sampled = {
            row["horizon"]: row["beta_iv"]
            for row in bootstrap_result["horizons"]
            if row.get("beta_iv") is not None
        }
        if not all(horizon in sampled for horizon in horizons):
            continue
        successful += 1
        max_deviations.append(
            max(abs(sampled[horizon] - point_by_horizon[horizon]) for horizon in horizons)
        )
        for horizon in horizons:
            marginal_samples[horizon].append(sampled[horizon])

    critical_value = _percentile(max_deviations, 0.95)
    bands = []
    for horizon in horizons:
        point = point_by_horizon[horizon]
        bands.append(
            {
                "horizon": horizon,
                "beta_iv": point,
                "joint_lower": None if critical_value is None else point - critical_value,
                "joint_upper": None if critical_value is None else point + critical_value,
                "marginal_bootstrap_ci95": [
                    _percentile(marginal_samples[horizon], 0.025),
                    _percentile(marginal_samples[horizon], 0.975),
                ],
            }
        )
    return {
        "status": "estimated" if successful else "unavailable",
        "method": "moving_block_bootstrap_sup_norm_joint_band",
        "replications_requested": replications,
        "successful_replications": successful,
        "block_length": effective_block_length,
        "seed": seed,
        "critical_value": critical_value,
        "bands": bands,
        "interpretation": (
            "The joint band uses the bootstrap distribution of the maximum "
            "absolute deviation across horizons, so it covers the IRF path "
            "rather than each horizon in isolation."
        ),
    }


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
    """Estimate local-projection responses with an external instrument."""
    from .transforms import run_iv_2sls

    if len(y) != len(endogenous_shock):
        raise ValueError("y and endogenous_shock must have the same length.")
    if len(y) != len(instrument):
        raise ValueError("instrument must align with y.")
    controls = controls or [[] for _ in y]
    if len(controls) != len(y):
        raise ValueError("controls must align with y.")
    horizons = horizons or [1, 2, 3]
    if any(horizon <= 0 for horizon in horizons):
        raise ValueError("horizons must be positive integers.")

    horizon_results = []
    for horizon in horizons:
        design = local_projection_design(
            y=y,
            shock=endogenous_shock,
            controls=controls,
            horizon=horizon,
        )
        nobs = len(design["y"])
        instruments_h = [[instrument[index]] for index in range(nobs)]
        endogenous_h = [row[0] for row in design["x"]]
        controls_h = [row[1:] for row in design["x"]]
        model = run_iv_2sls(
            y=design["y"],
            endogenous_x=endogenous_h,
            instruments=instruments_h,
            controls=controls_h,
            add_intercept=True,
            covariance_type=covariance_type,
            hac_lags=horizon if covariance_type.lower().replace("-", "_") in {"hac", "newey_west"} else None,
        )
        horizon_results.append(
            {
                "horizon": horizon,
                "beta_iv": model["coefficients"]["endogenous_hat"],
                "standard_error_iv": model["standard_errors"]["endogenous_hat"],
                "ci95_iv": model["confidence_intervals_95"]["endogenous_hat"],
                "first_stage_f_statistic": model["first_stage_f_statistic"],
                "first_stage_f_p_value": model["first_stage_f_p_value"],
                "weak_instrument_diagnostics": model["weak_instrument_diagnostics"],
                "anderson_rubin_test": model["anderson_rubin_test"],
                "anderson_rubin_confidence_set_95": model["anderson_rubin_confidence_set_95"],
                "nobs": model["nobs"],
                "covariance_type": model["covariance_type"],
                "hac_lags": model["hac_lags"],
                "durbin_watson": model["durbin_watson"],
                "model": model,
            }
        )

    joint_bands = _moving_block_bootstrap_joint_bands(
        y=y,
        endogenous_shock=endogenous_shock,
        instrument=instrument,
        controls=controls,
        horizons=horizons,
        covariance_type=covariance_type,
        point_results=horizon_results,
        replications=bootstrap_replications,
        block_length=bootstrap_block_length,
        seed=bootstrap_seed,
    )

    return {
        "model_family": "local_projection_iv",
        "status": "estimated",
        "estimand": "horizon-specific response to an instrumented policy shock",
        "instrument_role": (
            "The instrument should be a high-frequency policy surprise or another "
            "external shock proxy that is relevant for the policy move and "
            "orthogonal to other macro shocks."
        ),
        "horizons": horizon_results,
        "joint_confidence_bands": joint_bands,
        "identification": (
            "LP-IV is causal only if the instrument is relevant, exogenous, and "
            "affects the outcome through the endogenous policy shock."
        ),
    }


def _solve_model_linear_system(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    augmented = [row[:] + [b_value] for row, b_value in zip(a, b)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(augmented[row][col]))
        if math.isclose(augmented[pivot][col], 0.0, abs_tol=1e-12):
            raise ValueError("Structural model linear system is singular.")
        augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        pivot_value = augmented[col][col]
        augmented[col] = [value / pivot_value for value in augmented[col]]
        for row in range(n):
            if row == col:
                continue
            factor = augmented[row][col]
            augmented[row] = [
                current - factor * pivot_current
                for current, pivot_current in zip(augmented[row], augmented[col])
            ]
    return [row[-1] for row in augmented]


def _nk_qz_diagnostics(
    beta: float,
    sigma: float,
    kappa: float,
    phi_pi: float,
    phi_x: float,
    rho_i: float,
) -> dict[str, Any]:
    try:
        import numpy as np
        from scipy.linalg import qz  # type: ignore[import-not-found]
    except Exception as exc:  # pragma: no cover - depends on optional scipy runtime
        return {
            "status": "unavailable",
            "method": "scipy.linalg.qz",
            "issue": str(exc),
            "install": 'python -m pip install -e ".[econometrics]"',
        }

    # B y_t = A E_t[y_(t+1)] + policy-state terms. The QZ roots are used for
    # Blanchard-Kahn-style determinacy diagnostics, while the compact fixed
    # point below still constructs the displayed IRF.
    a_matrix = np.array(
        [
            [1.0, 1.0 / sigma, 0.0],
            [0.0, beta, 0.0],
            [0.0, 0.0, 0.0],
        ],
        dtype=np.float64,
    )
    b_matrix = np.array(
        [
            [1.0, 0.0, 1.0 / sigma],
            [-kappa, 1.0, 0.0],
            [(1.0 - rho_i) * phi_x, (1.0 - rho_i) * phi_pi, -1.0],
        ],
        dtype=np.float64,
    )
    try:
        aa, bb, _q, _z = qz(b_matrix, a_matrix, output="complex")
    except Exception as exc:  # pragma: no cover - rare numerical backend failure
        return {"status": "error", "method": "scipy.linalg.qz", "issue": str(exc)}

    roots = []
    unstable_count = 0
    for alpha, beta_value in zip(np.diag(aa), np.diag(bb)):
        if abs(beta_value) < 1e-12:
            root_payload = {
                "real": None,
                "imag": None,
                "modulus": 1e12,
                "infinite_root": True,
                "classification": "infinite_unstable",
            }
            unstable_count += 1
        else:
            root = alpha / beta_value
            modulus = abs(root)
            is_unstable = modulus > 1.0 + 1e-8
            unstable_count += int(is_unstable)
            root_payload = {
                "real": float(root.real),
                "imag": float(root.imag),
                "modulus": float(modulus),
                "infinite_root": False,
                "classification": "unstable" if is_unstable else "stable",
            }
        roots.append(root_payload)

    forward_looking_count = 2
    return {
        "status": "estimated",
        "method": "scipy.linalg.qz_generalized_schur",
        "system": "B y_t = A E_t[y_(t+1)] for y_t=[output_gap,inflation,nominal_rate]",
        "generalized_eigenvalues": roots,
        "unstable_root_count": unstable_count,
        "forward_looking_variable_count": forward_looking_count,
        "bk_condition_satisfied": unstable_count == forward_looking_count,
        "interpretation": (
            "The Blanchard-Kahn root-count diagnostic compares unstable "
            "generalized eigenvalues with the number of jump variables. This "
            "is a QZ determinacy diagnostic for the compact NK system."
        ),
    }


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
    tolerance: float = 1e-10,
    max_iter: int = 500,
) -> dict[str, Any]:
    """Solve a compact three-equation New Keynesian DSGE policy-rule IRF."""
    if not 0 < beta < 1.1:
        raise ValueError("beta must be positive and near the discount-factor range.")
    if sigma <= 0:
        raise ValueError("sigma must be positive.")
    if kappa <= 0:
        raise ValueError("kappa must be positive.")
    if not 0 <= rho_i < 1:
        raise ValueError("rho_i must be in [0, 1).")
    if abs(shock_persistence) >= 1:
        raise ValueError("shock_persistence must be stationary with absolute value below 1.")
    if horizons <= 0:
        raise ValueError("horizons must be positive.")

    x_coef = [0.0, 0.0]
    pi_coef = [0.0, 0.0]
    rate_coef = [0.0, 0.0]
    converged = False
    iterations = 0

    for iteration in range(1, max_iter + 1):
        solved_columns = []
        for lagged_rate_state, shock_state in [(1.0, 0.0), (0.0, 1.0)]:
            rate_expectation_coef = (
                (1.0 / sigma)
                - x_coef[0]
                - (pi_coef[0] / sigma)
            )
            shock_expectation_coef = (
                -x_coef[1] * shock_persistence
                - (pi_coef[1] * shock_persistence / sigma)
            )
            system = [
                [1.0, 0.0, rate_expectation_coef],
                [-kappa, 1.0, -beta * pi_coef[0]],
                [-(1.0 - rho_i) * phi_x, -(1.0 - rho_i) * phi_pi, 1.0],
            ]
            rhs = [
                -shock_expectation_coef * shock_state,
                beta * pi_coef[1] * shock_persistence * shock_state,
                rho_i * lagged_rate_state + shock_state,
            ]
            solved_columns.append(_solve_model_linear_system(system, rhs))

        new_x_coef = [solved_columns[0][0], solved_columns[1][0]]
        new_pi_coef = [solved_columns[0][1], solved_columns[1][1]]
        new_rate_coef = [solved_columns[0][2], solved_columns[1][2]]
        diff = max(
            max(abs(new_x_coef[index] - x_coef[index]) for index in range(2)),
            max(abs(new_pi_coef[index] - pi_coef[index]) for index in range(2)),
            max(abs(new_rate_coef[index] - rate_coef[index]) for index in range(2)),
        )
        x_coef = new_x_coef
        pi_coef = new_pi_coef
        rate_coef = new_rate_coef
        iterations = iteration
        if diff < tolerance:
            converged = True
            break

    shock = shock_size
    lagged_rate = 0.0
    irf = []
    for horizon in range(horizons + 1):
        output_gap = x_coef[0] * lagged_rate + x_coef[1] * shock
        inflation = pi_coef[0] * lagged_rate + pi_coef[1] * shock
        nominal_rate = rate_coef[0] * lagged_rate + rate_coef[1] * shock
        irf.append(
            {
                "horizon": horizon,
                "output_gap": output_gap,
                "inflation": inflation,
                "nominal_rate": nominal_rate,
                "policy_shock": shock,
            }
        )
        lagged_rate = nominal_rate
        shock *= shock_persistence

    taylor_principle_metric = phi_pi + ((1.0 - beta) / kappa) * phi_x
    qz_diagnostics = _nk_qz_diagnostics(
        beta=beta,
        sigma=sigma,
        kappa=kappa,
        phi_pi=phi_pi,
        phi_x=phi_x,
        rho_i=rho_i,
    )
    determinate = converged and taylor_principle_metric > 1.0
    return {
        "model_family": "structural_nk_dsge_solver",
        "status": "solved" if converged else "nonconverged",
        "algorithm": (
            "Compact fixed-point IRF solver with an optional SciPy generalized "
            "Schur/QZ Blanchard-Kahn root-count diagnostic."
        ),
        "equations": [
            "x_t = E_t x_(t+1) - (1/sigma)(i_t - E_t pi_(t+1) - r^n_t)",
            "pi_t = beta E_t pi_(t+1) + kappa x_t + u_t",
            "i_t = rho_i i_(t-1) + (1-rho_i)(phi_pi pi_t + phi_x x_t) + eps_t",
        ],
        "parameters": {
            "beta": beta,
            "sigma": sigma,
            "kappa": kappa,
            "phi_pi": phi_pi,
            "phi_x": phi_x,
            "rho_i": rho_i,
            "shock_size": shock_size,
            "shock_persistence": shock_persistence,
        },
        "determinacy": {
            "taylor_principle_metric": taylor_principle_metric,
            "determinate_proxy": determinate,
            "condition": "phi_pi + ((1-beta)/kappa) * phi_x > 1",
            "qz_bk_condition_satisfied": qz_diagnostics.get("bk_condition_satisfied"),
        },
        "qz_diagnostics": qz_diagnostics,
        "iterations": iterations,
        "policy_function_coefficients": {
            "output_gap": {"lagged_rate": x_coef[0], "policy_shock": x_coef[1]},
            "inflation": {"lagged_rate": pi_coef[0], "policy_shock": pi_coef[1]},
            "nominal_rate": {"lagged_rate": rate_coef[0], "policy_shock": rate_coef[1]},
        },
        "irf": irf,
        "interpretation": (
            "A contractionary nominal-rate shock should lower the model output "
            "gap and inflation on impact under standard determinacy parameters. "
            "The result is structural only conditional on the three-equation NK "
            "model and calibration."
        ),
    }


def tvp_svar_stochastic_volatility_diagnostic(
    series: dict[str, list[dict[str, Any]]],
    window: int = 5,
    lag: int = 1,
) -> dict[str, Any]:
    """Estimate rolling VAR coefficients and volatility paths as a TVP-SVAR-SV proxy."""
    from .transforms import run_ols

    if len(series) < 2:
        raise ValueError("TVP-SVAR diagnostic requires at least two series.")
    if lag != 1:
        raise ValueError("The lightweight TVP-SVAR diagnostic currently supports lag=1.")
    variable_names = list(series)
    min_window = len(variable_names) + 2
    if window < min_window:
        raise ValueError(f"window must be at least {min_window} for this variable set.")

    lookups = {
        name: dict(valid_values(observations))
        for name, observations in series.items()
    }
    common_dates = sorted(set.intersection(*(set(values) for values in lookups.values())))
    rows = [
        {
            "date": current_date,
            **{name: lookups[name][current_date] for name in variable_names},
        }
        for current_date in common_dates
    ]
    if len(rows) < window + lag:
        return {
            "model_family": "tvp_svar_stochastic_volatility",
            "status": "insufficient_data",
            "variables": variable_names,
            "nobs": len(rows),
            "required_observations": window + lag,
            "rolling_windows": [],
        }

    rolling_windows = []
    for end_index in range(lag + window - 1, len(rows)):
        sample_indices = list(range(end_index - window + 1, end_index + 1))
        x_matrix = [
            [rows[index - lag][name] for name in variable_names]
            for index in sample_indices
        ]
        equations = {}
        for response_name in variable_names:
            y_values = [rows[index][response_name] for index in sample_indices]
            model = run_ols(
                y=y_values,
                x=x_matrix,
                add_intercept=True,
                covariance_type="classic",
            )
            residual_variance = model["residual_variance"]
            if residual_variance is None:
                residual_variance = mean(residual**2 for residual in model["residuals"])
            residual_variance = max(residual_variance, 1e-12)
            equations[response_name] = {
                "intercept": model["coefficients"]["intercept"],
                "lag_coefficients": {
                    f"L1_{predictor_name}": model["coefficients"][f"x{index + 1}"]
                    for index, predictor_name in enumerate(variable_names)
                },
                "residual_volatility": math.sqrt(residual_variance),
                "log_variance": math.log(residual_variance),
                "r_squared": model["r_squared"],
            }

        rolling_windows.append(
            {
                "date": rows[end_index]["date"],
                "sample_start": rows[sample_indices[0]]["date"],
                "sample_end": rows[sample_indices[-1]]["date"],
                "equations": equations,
            }
        )

    policy_to_activity_path = []
    if len(variable_names) >= 2:
        shock_name = variable_names[0]
        response_name = variable_names[1]
        coefficient_name = f"L1_{shock_name}"
        policy_to_activity_path = [
            {
                "date": window_result["date"],
                "response": response_name,
                "shock_proxy": shock_name,
                "lag_coefficient": window_result["equations"][response_name]["lag_coefficients"][
                    coefficient_name
                ],
                "response_volatility": window_result["equations"][response_name][
                    "residual_volatility"
                ],
            }
            for window_result in rolling_windows
        ]

    return {
        "model_family": "tvp_svar_stochastic_volatility",
        "status": "estimated_rolling_proxy",
        "algorithm": (
            "Rolling VAR(1) coefficients with equation-level residual "
            "volatility as a stochastic-volatility proxy; not a full Bayesian "
            "TVP-SVAR Gibbs sampler."
        ),
        "variables": variable_names,
        "nobs": len(rows),
        "window": window,
        "lag": lag,
        "rolling_windows": rolling_windows,
        "policy_to_activity_path": policy_to_activity_path,
        "latest": rolling_windows[-1] if rolling_windows else None,
        "interpretation": (
            "Large movements in rolling lag coefficients or residual volatility "
            "flag regime dependence that a fixed-parameter VAR or single-equation "
            "local projection can miss."
        ),
    }
