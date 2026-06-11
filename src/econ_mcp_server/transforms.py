from __future__ import annotations

import math
from datetime import date
from statistics import mean, pstdev
from typing import Any

try:
    import numpy as np

    HAS_NUMPY = True
except ImportError:  # pragma: no cover - depends on optional environment
    np = None  # type: ignore[assignment]
    HAS_NUMPY = False

_LAST_LINEAR_SOLVER = "python_gauss_jordan"


def clean_observations(observations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cleaned = []
    for row in observations:
        value = row.get("value")
        if value in (None, "", ".", "NaN"):
            numeric_value = None
        else:
            numeric_value = float(value)
        cleaned.append({"date": row["date"], "value": numeric_value})
    return sorted(cleaned, key=lambda row: row["date"])


def _same_period_previous_year(date_text: str) -> str:
    current = date.fromisoformat(date_text)
    try:
        previous = current.replace(year=current.year - 1)
    except ValueError:
        previous = current.replace(year=current.year - 1, day=28)
    return previous.isoformat()


def compute_yoy(observations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compute year-over-year percent change from level observations."""
    rows = clean_observations(observations)
    lookup = {row["date"]: row["value"] for row in rows}
    output = []
    for row in rows:
        value = row["value"]
        previous_value = lookup.get(_same_period_previous_year(row["date"]))
        if value is None or previous_value in (None, 0):
            yoy_value = None
        else:
            yoy_value = (value / previous_value - 1.0) * 100.0
        output.append(
            {
                "date": row["date"],
                "value": yoy_value,
                "source_value": value,
                "previous_year_value": previous_value,
            }
        )
    return output


def compute_mom_annualized(
    observations: list[dict[str, Any]],
    periods_per_year: int = 12,
) -> list[dict[str, Any]]:
    """Compute annualized period-over-period percent change."""
    rows = clean_observations(observations)
    output = []
    previous_value = None
    for row in rows:
        value = row["value"]
        if value is None or previous_value in (None, 0):
            growth = None
        else:
            growth = ((value / previous_value) ** periods_per_year - 1.0) * 100.0
        output.append({"date": row["date"], "value": growth, "source_value": value})
        previous_value = value
    return output


def moving_average(observations: list[dict[str, Any]], window: int = 3) -> list[dict[str, Any]]:
    rows = clean_observations(observations)
    output = []
    values: list[float] = []
    for row in rows:
        if row["value"] is not None:
            values.append(row["value"])
        if len(values) < window:
            output.append({"date": row["date"], "value": None})
        else:
            output.append({"date": row["date"], "value": mean(values[-window:])})
    return output


def standardize(observations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = clean_observations(observations)
    valid_values = [row["value"] for row in rows if row["value"] is not None]
    if not valid_values:
        return [{"date": row["date"], "value": None} for row in rows]
    center = mean(valid_values)
    scale = pstdev(valid_values)
    output = []
    for row in rows:
        if row["value"] is None or scale == 0:
            value = None
        else:
            value = (row["value"] - center) / scale
        output.append({"date": row["date"], "value": value})
    return output


def merge_series(series_payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge named observation lists into date-indexed rows."""
    merged: dict[str, dict[str, Any]] = {}
    for payload in series_payloads:
        name = payload["name"]
        for row in clean_observations(payload["observations"]):
            merged.setdefault(row["date"], {"date": row["date"]})
            merged[row["date"]][name] = row["value"]
    return [merged[key] for key in sorted(merged)]


def _as_matrix(x: list[Any]) -> list[list[float]]:
    if not x:
        return []
    if isinstance(x[0], (int, float)):
        return [[float(value)] for value in x]
    return [[float(value) for value in row] for row in x]


def _solve_linear_system(a: list[list[float]], b: list[float]) -> list[float]:
    global _LAST_LINEAR_SOLVER
    if HAS_NUMPY and np is not None:
        try:
            a_arr = np.asarray(a, dtype=np.float64)
            b_arr = np.asarray(b, dtype=np.float64)
            solution = np.linalg.lstsq(a_arr, b_arr, rcond=None)[0]
            _LAST_LINEAR_SOLVER = "numpy_lstsq_svd"
            return [float(value) for value in solution.tolist()]
        except Exception:
            _LAST_LINEAR_SOLVER = "python_gauss_jordan"

    n = len(b)
    augmented = [row[:] + [b_value] for row, b_value in zip(a, b)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(augmented[row][col]))
        if math.isclose(augmented[pivot][col], 0.0, abs_tol=1e-12):
            raise ValueError("OLS design matrix is singular.")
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
    _LAST_LINEAR_SOLVER = "python_gauss_jordan"
    return [row[-1] for row in augmented]


def _invert_matrix(matrix: list[list[float]]) -> list[list[float]]:
    global _LAST_LINEAR_SOLVER
    if HAS_NUMPY and np is not None:
        try:
            inverse = np.linalg.pinv(np.asarray(matrix, dtype=np.float64), rcond=1e-12)
            _LAST_LINEAR_SOLVER = "numpy_pinv_svd"
            return [[float(value) for value in row] for row in inverse.tolist()]
        except Exception:
            _LAST_LINEAR_SOLVER = "python_gauss_jordan"

    k = len(matrix)
    inverse_columns = []
    for index in range(k):
        unit_vector = [0.0 for _ in range(k)]
        unit_vector[index] = 1.0
        inverse_columns.append(_solve_linear_system(matrix, unit_vector))
    return [[inverse_columns[col][row] for col in range(k)] for row in range(k)]


def _matmul(left: list[list[float]], right: list[list[float]]) -> list[list[float]]:
    rows = len(left)
    cols = len(right[0])
    inner = len(right)
    return [
        [sum(left[row][idx] * right[idx][col] for idx in range(inner)) for col in range(cols)]
        for row in range(rows)
    ]


def _classic_covariance(
    xtx_inverse: list[list[float]],
    residual_variance: float | None,
) -> list[list[float]] | None:
    if residual_variance is None:
        return None
    return [
        [residual_variance * value for value in row]
        for row in xtx_inverse
    ]


def _hac_covariance(
    design: list[list[float]],
    residuals: list[float],
    xtx_inverse: list[list[float]],
    max_lag: int,
) -> list[list[float]]:
    """Newey-West HAC covariance using Bartlett kernel weights."""
    nobs = len(design)
    k = len(design[0])
    lag = max(0, min(max_lag, nobs - 1))
    meat = [[0.0 for _ in range(k)] for _ in range(k)]

    scores = [
        [value * residual for value in row]
        for row, residual in zip(design, residuals)
    ]

    for score in scores:
        for i in range(k):
            for j in range(k):
                meat[i][j] += score[i] * score[j]

    for current_lag in range(1, lag + 1):
        weight = 1.0 - current_lag / (lag + 1.0)
        for index in range(current_lag, nobs):
            current = scores[index]
            lagged = scores[index - current_lag]
            for i in range(k):
                for j in range(k):
                    covariance = weight * current[i] * lagged[j]
                    meat[i][j] += covariance
                    meat[j][i] += covariance

    # Small-sample correction analogous to HC1. This keeps the reported HAC
    # standard errors conservative in the compact demonstration samples.
    correction = nobs / max(1, nobs - k)
    meat = [[correction * value for value in row] for row in meat]
    return _matmul(_matmul(xtx_inverse, meat), xtx_inverse)


def _cluster_covariance(
    design: list[list[float]],
    residuals: list[float],
    xtx_inverse: list[list[float]],
    cluster_ids: list[str],
) -> list[list[float]]:
    """One-way cluster-robust covariance for grouped macro panel residuals."""
    if len(cluster_ids) != len(design):
        raise ValueError("cluster_ids must align with the design matrix.")
    nobs = len(design)
    k = len(design[0])
    grouped_scores: dict[str, list[float]] = {}
    for row, residual, cluster_id in zip(design, residuals, cluster_ids):
        score = grouped_scores.setdefault(cluster_id, [0.0 for _ in range(k)])
        for index, value in enumerate(row):
            score[index] += value * residual

    if len(grouped_scores) < 2:
        raise ValueError("Clustered standard errors require at least two clusters.")

    meat = [[0.0 for _ in range(k)] for _ in range(k)]
    for score in grouped_scores.values():
        for i in range(k):
            for j in range(k):
                meat[i][j] += score[i] * score[j]

    cluster_count = len(grouped_scores)
    correction = (cluster_count / (cluster_count - 1.0)) * ((nobs - 1.0) / max(1.0, nobs - k))
    meat = [[correction * value for value in row] for row in meat]
    return _matmul(_matmul(xtx_inverse, meat), xtx_inverse)


def _durbin_watson(residuals: list[float]) -> float | None:
    denominator = sum(residual**2 for residual in residuals)
    if math.isclose(denominator, 0.0, abs_tol=1e-12):
        return None
    numerator = sum(
        (residuals[index] - residuals[index - 1]) ** 2
        for index in range(1, len(residuals))
    )
    return numerator / denominator


def _matrix_condition_number(design: list[list[float]]) -> float | None:
    if not HAS_NUMPY or np is None:
        return None
    try:
        value = float(np.linalg.cond(np.asarray(design, dtype=np.float64)))
        return value if math.isfinite(value) else 1e12
    except Exception:
        return None


def _variance_inflation_factors(
    design: list[list[float]],
    names: list[str],
) -> dict[str, float | None]:
    if not design or len(design[0]) <= 1:
        return {}
    output: dict[str, float | None] = {}
    column_count = len(design[0])
    for target_index, name in enumerate(names):
        if name == "intercept":
            continue
        target = [row[target_index] for row in design]
        target_mean = mean(target)
        target_tss = sum((value - target_mean) ** 2 for value in target)
        if math.isclose(target_tss, 0.0, abs_tol=1e-12):
            output[name] = None
            continue
        other_indices = [index for index in range(column_count) if index != target_index]
        other_design = [[row[index] for index in other_indices] for row in design]
        xtx = [[0.0 for _ in other_indices] for _ in other_indices]
        xty = [0.0 for _ in other_indices]
        for row, y_value in zip(other_design, target):
            for i in range(len(other_indices)):
                xty[i] += row[i] * y_value
                for j in range(len(other_indices)):
                    xtx[i][j] += row[i] * row[j]
        beta = _solve_linear_system(xtx, xty)
        fitted = [sum(coef * value for coef, value in zip(beta, row)) for row in other_design]
        residual_sse = sum((actual - predicted) ** 2 for actual, predicted in zip(target, fitted))
        r_squared = 1.0 - residual_sse / target_tss
        if r_squared >= 1.0:
            output[name] = 1e12
        else:
            output[name] = 1.0 / max(1e-12, 1.0 - r_squared)
    return output


def _covariance_to_diagnostics(
    covariance_matrix: list[list[float]] | None,
    names: list[str],
    beta: list[float],
) -> tuple[dict[str, float | None], dict[str, list[float] | None], dict[str, float | None]]:
    standard_errors: dict[str, float | None] = {name: None for name in names}
    confidence_intervals_95: dict[str, list[float] | None] = {name: None for name in names}
    t_statistics: dict[str, float | None] = {name: None for name in names}
    if covariance_matrix is None:
        return standard_errors, confidence_intervals_95, t_statistics
    for index, name in enumerate(names):
        standard_error = math.sqrt(max(covariance_matrix[index][index], 0.0))
        standard_errors[name] = standard_error
        confidence_intervals_95[name] = [
            beta[index] - 1.96 * standard_error,
            beta[index] + 1.96 * standard_error,
        ]
        if not math.isclose(standard_error, 0.0, abs_tol=1e-12):
            t_statistics[name] = beta[index] / standard_error
    return standard_errors, confidence_intervals_95, t_statistics


def _default_hac_lag(nobs: int) -> int:
    if nobs <= 1:
        return 0
    return min(nobs - 1, max(1, int(math.floor(4 * (nobs / 100.0) ** (2.0 / 9.0)))))


def _f_distribution_p_value(statistic: float | None, df_numerator: int, df_denominator: int) -> float | None:
    if statistic is None or df_denominator <= 0:
        return None
    try:
        from scipy.stats import f as f_distribution  # type: ignore[import-not-found]

        return float(f_distribution.sf(statistic, df_numerator, df_denominator))
    except Exception:  # pragma: no cover - depends on optional scipy runtime
        return None


def _nested_model_f_statistic(
    full_r2: float | None,
    restricted_r2: float | None,
    restriction_count: int,
    denominator_df: int,
) -> float | None:
    if (
        full_r2 is None
        or restricted_r2 is None
        or restriction_count <= 0
        or denominator_df <= 0
        or math.isclose(1.0 - full_r2, 0.0, abs_tol=1e-12)
    ):
        return None
    numerator = (full_r2 - restricted_r2) / restriction_count
    denominator = (1.0 - full_r2) / denominator_df
    return numerator / denominator


def _run_ols_from_design(
    y_values: list[float],
    design: list[list[float]],
    names: list[str],
    covariance_type: str = "classic",
    hac_lags: int | None = None,
    cluster_ids: list[str] | None = None,
) -> dict[str, Any]:
    if len(y_values) != len(design):
        raise ValueError("y and x must have the same number of observations.")
    if not y_values:
        raise ValueError("OLS requires at least one observation.")
    if not design or not design[0]:
        raise ValueError("OLS requires at least one regressor or intercept.")
    if len(names) != len(design[0]):
        raise ValueError("Coefficient names must match the design matrix width.")

    k = len(design[0])
    xtx = [[0.0 for _ in range(k)] for _ in range(k)]
    xty = [0.0 for _ in range(k)]
    for row, y_value in zip(design, y_values):
        for i in range(k):
            xty[i] += row[i] * y_value
            for j in range(k):
                xtx[i][j] += row[i] * row[j]

    beta = _solve_linear_system(xtx, xty)
    fitted = [sum(coef * value for coef, value in zip(beta, row)) for row in design]
    residuals = [actual - predicted for actual, predicted in zip(y_values, fitted)]
    y_mean = mean(y_values)
    sse = sum(residual**2 for residual in residuals)
    tss = sum((value - y_mean) ** 2 for value in y_values)
    r_squared = None if math.isclose(tss, 0.0, abs_tol=1e-12) else 1.0 - sse / tss

    degrees_of_freedom = len(y_values) - k
    residual_variance = sse / degrees_of_freedom if degrees_of_freedom > 0 else None
    xtx_inverse = _invert_matrix(xtx)
    covariance_key = covariance_type.lower().replace("-", "_")
    effective_hac_lags = None
    effective_cluster_count = None
    if covariance_key in {"classic", "classical", "ols"}:
        covariance_matrix = _classic_covariance(xtx_inverse, residual_variance)
        covariance_label = "classic"
    elif covariance_key in {"hac", "newey_west", "neweywest"}:
        effective_hac_lags = _default_hac_lag(len(y_values)) if hac_lags is None else hac_lags
        covariance_matrix = _hac_covariance(
            design=design,
            residuals=residuals,
            xtx_inverse=xtx_inverse,
            max_lag=effective_hac_lags,
        )
        covariance_label = "hac_newey_west"
    elif covariance_key in {"cluster", "clustered", "clustered_entity", "cluster_entity"}:
        if cluster_ids is None:
            raise ValueError("cluster_ids are required for clustered standard errors.")
        covariance_matrix = _cluster_covariance(
            design=design,
            residuals=residuals,
            xtx_inverse=xtx_inverse,
            cluster_ids=cluster_ids,
        )
        covariance_label = "clustered"
        effective_cluster_count = len(set(cluster_ids))
    else:
        raise ValueError("covariance_type must be 'classic', 'hac', or 'cluster'.")

    standard_errors, confidence_intervals_95, t_statistics = _covariance_to_diagnostics(
        covariance_matrix=covariance_matrix,
        names=names,
        beta=beta,
    )
    durbin_watson = _durbin_watson(residuals)
    variance_inflation_factors = _variance_inflation_factors(design, names)
    max_vif = max(
        (value for value in variance_inflation_factors.values() if value is not None),
        default=None,
    )

    return {
        "nobs": len(y_values),
        "degrees_of_freedom": degrees_of_freedom,
        "coefficients": dict(zip(names, beta)),
        "linear_solver": _LAST_LINEAR_SOLVER,
        "condition_number": _matrix_condition_number(design),
        "covariance_type": covariance_label,
        "hac_lags": effective_hac_lags,
        "cluster_count": effective_cluster_count,
        "covariance_matrix": covariance_matrix,
        "standard_errors": standard_errors,
        "confidence_intervals_95": confidence_intervals_95,
        "t_statistics": t_statistics,
        "variance_inflation_factors": variance_inflation_factors,
        "diagnostic_flags": {
            "serial_autocorrelation_risk": (
                durbin_watson is not None and (durbin_watson < 1.2 or durbin_watson > 2.8)
            ),
            "multicollinearity_risk": max_vif is not None and max_vif > 10.0,
            "small_sample_degrees_of_freedom": degrees_of_freedom < 5,
        },
        "residual_variance": residual_variance,
        "r_squared": r_squared,
        "durbin_watson": durbin_watson,
        "fitted": fitted,
        "residuals": residuals,
    }


def run_ols(
    y: list[float],
    x: list[Any],
    add_intercept: bool = True,
    covariance_type: str = "classic",
    hac_lags: int | None = None,
) -> dict[str, Any]:
    """Run small OLS regressions without external dependencies."""
    y_values = [float(value) for value in y]
    x_matrix = _as_matrix(x)
    design = []
    for row in x_matrix:
        design.append(([1.0] if add_intercept else []) + row)
    if not design:
        raise ValueError("OLS requires at least one observation.")

    k = len(design[0])
    names = []
    if add_intercept:
        names.append("intercept")
    names.extend(f"x{i + 1}" for i in range(k - len(names)))
    return _run_ols_from_design(
        y_values=y_values,
        design=design,
        names=names,
        covariance_type=covariance_type,
        hac_lags=hac_lags,
    )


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
    """Estimate a compact single-endogenous-regressor 2SLS model.

    The coefficient is the standard fitted-first-stage 2SLS estimate. Reported
    uncertainty uses the same local covariance engine as OLS on the second-stage
    design, so production IV work should still compare against a dedicated IV
    package for larger samples.
    """
    y_values = [float(value) for value in y]
    endogenous_values = [float(value) for value in endogenous_x]
    instrument_matrix = _as_matrix(instruments)
    control_matrix = _as_matrix(controls or [[] for _ in y_values])

    if not y_values:
        raise ValueError("2SLS requires at least one observation.")
    if len(endogenous_values) != len(y_values):
        raise ValueError("endogenous_x must align with y.")
    if len(instrument_matrix) != len(y_values):
        raise ValueError("instruments must align with y.")
    if len(control_matrix) != len(y_values):
        raise ValueError("controls must align with y.")
    if not instrument_matrix or not instrument_matrix[0]:
        raise ValueError("2SLS requires at least one excluded instrument.")

    instrument_count = len(instrument_matrix[0])
    control_count = len(control_matrix[0]) if control_matrix and control_matrix[0] else 0

    first_stage_design = []
    for instrument_row, control_row in zip(instrument_matrix, control_matrix):
        first_stage_design.append(
            ([1.0] if add_intercept else []) + instrument_row + list(control_row)
        )
    first_stage_names = []
    if add_intercept:
        first_stage_names.append("intercept")
    first_stage_names.extend(f"z{i + 1}" for i in range(instrument_count))
    first_stage_names.extend(f"c{i + 1}" for i in range(control_count))

    first_stage = _run_ols_from_design(
        y_values=endogenous_values,
        design=first_stage_design,
        names=first_stage_names,
        covariance_type=covariance_type,
        hac_lags=hac_lags,
    )
    fitted_endogenous = first_stage["fitted"]

    second_stage_design = []
    for fitted_value, control_row in zip(fitted_endogenous, control_matrix):
        second_stage_design.append(
            ([1.0] if add_intercept else []) + [fitted_value] + list(control_row)
        )
    second_stage_names = []
    if add_intercept:
        second_stage_names.append("intercept")
    second_stage_names.append("endogenous_hat")
    second_stage_names.extend(f"c{i + 1}" for i in range(control_count))

    second_stage = _run_ols_from_design(
        y_values=y_values,
        design=second_stage_design,
        names=second_stage_names,
        covariance_type=covariance_type,
        hac_lags=hac_lags,
    )

    restricted_first_stage = None
    first_stage_f_statistic = None
    first_stage_f_p_value = None
    first_stage_denominator_df = len(y_values) - len(first_stage_design[0])
    if add_intercept or control_count:
        restricted_design = []
        for control_row in control_matrix:
            restricted_design.append(([1.0] if add_intercept else []) + list(control_row))
        restricted_names = []
        if add_intercept:
            restricted_names.append("intercept")
        restricted_names.extend(f"c{i + 1}" for i in range(control_count))
        restricted_first_stage = _run_ols_from_design(
            y_values=endogenous_values,
            design=restricted_design,
            names=restricted_names,
            covariance_type="classic",
        )
        full_r2 = first_stage["r_squared"]
        restricted_r2 = restricted_first_stage["r_squared"]
        first_stage_f_statistic = _nested_model_f_statistic(
            full_r2=full_r2,
            restricted_r2=restricted_r2,
            restriction_count=instrument_count,
            denominator_df=first_stage_denominator_df,
        )
        first_stage_f_p_value = _f_distribution_p_value(
            first_stage_f_statistic,
            instrument_count,
            first_stage_denominator_df,
        )

    def anderson_rubin_for_beta(beta_null: float) -> dict[str, Any]:
        if not (add_intercept or control_count):
            return {
                "status": "unavailable",
                "reason": "Anderson-Rubin diagnostic requires an intercept or controls.",
            }
        transformed_y = [
            y_value - beta_null * endogenous_value
            for y_value, endogenous_value in zip(y_values, endogenous_values)
        ]
        full_design = []
        restricted_design = []
        for instrument_row, control_row in zip(instrument_matrix, control_matrix):
            full_design.append(([1.0] if add_intercept else []) + instrument_row + list(control_row))
            restricted_design.append(([1.0] if add_intercept else []) + list(control_row))
        full_names = []
        restricted_names = []
        if add_intercept:
            full_names.append("intercept")
            restricted_names.append("intercept")
        full_names.extend(f"z{i + 1}" for i in range(instrument_count))
        full_names.extend(f"c{i + 1}" for i in range(control_count))
        restricted_names.extend(f"c{i + 1}" for i in range(control_count))
        full_model = _run_ols_from_design(
            y_values=transformed_y,
            design=full_design,
            names=full_names,
            covariance_type="classic",
        )
        restricted_model = _run_ols_from_design(
            y_values=transformed_y,
            design=restricted_design,
            names=restricted_names,
            covariance_type="classic",
        )
        denominator_df = len(y_values) - len(full_design[0])
        statistic = _nested_model_f_statistic(
            full_r2=full_model["r_squared"],
            restricted_r2=restricted_model["r_squared"],
            restriction_count=instrument_count,
            denominator_df=denominator_df,
        )
        p_value = _f_distribution_p_value(statistic, instrument_count, denominator_df)
        return {
            "status": "estimated" if statistic is not None else "unavailable",
            "null_beta": beta_null,
            "statistic": statistic,
            "p_value": p_value,
            "df_numerator": instrument_count,
            "df_denominator": denominator_df,
            "reject_5_percent": p_value is not None and p_value < 0.05,
        }

    ar_test = anderson_rubin_for_beta(ar_null_beta)
    beta_hat = second_stage["coefficients"]["endogenous_hat"]
    beta_se = second_stage["standard_errors"]["endogenous_hat"]
    ar_confidence_set: dict[str, Any]
    if beta_se is None:
        ar_confidence_set = {"status": "unavailable", "reason": "second-stage standard error is unavailable"}
    else:
        span = max(1.0, abs(beta_hat) * 2.0, 4.0 * beta_se)
        grid = [beta_hat - span + (2.0 * span * index / 80.0) for index in range(81)]
        accepted = []
        for beta_null in grid:
            diagnostic = anderson_rubin_for_beta(beta_null)
            p_value = diagnostic.get("p_value")
            if p_value is not None and p_value >= 0.05:
                accepted.append(beta_null)
        ar_confidence_set = {
            "status": "estimated" if accepted else "empty_on_grid",
            "level": 0.95,
            "grid_points": len(grid),
            "lower": min(accepted) if accepted else None,
            "upper": max(accepted) if accepted else None,
            "method": "Anderson-Rubin grid inversion over beta_null values",
        }

    weak_instrument_flag = first_stage_f_statistic is not None and first_stage_f_statistic < 10.0

    return {
        "estimator": "2SLS",
        "nobs": len(y_values),
        "endogenous_regressor": "endogenous_x",
        "instrument_count": instrument_count,
        "control_count": control_count,
        "first_stage": first_stage,
        "restricted_first_stage": restricted_first_stage,
        "first_stage_f_statistic": first_stage_f_statistic,
        "first_stage_f_p_value": first_stage_f_p_value,
        "weak_instrument_diagnostics": {
            "first_stage_f_statistic": first_stage_f_statistic,
            "first_stage_f_p_value": first_stage_f_p_value,
            "rule_of_thumb_threshold": 10.0,
            "weak_instrument_flag": weak_instrument_flag,
            "interpretation": (
                "First-stage F below 10 is a weak-instrument warning; use "
                "Anderson-Rubin inference and validated instruments before "
                "making causal claims."
            ),
        },
        "anderson_rubin_test": ar_test,
        "anderson_rubin_confidence_set_95": ar_confidence_set,
        "second_stage": second_stage,
        "coefficients": second_stage["coefficients"],
        "standard_errors": second_stage["standard_errors"],
        "confidence_intervals_95": second_stage["confidence_intervals_95"],
        "t_statistics": second_stage["t_statistics"],
        "covariance_type": second_stage["covariance_type"],
        "hac_lags": second_stage["hac_lags"],
        "durbin_watson": second_stage["durbin_watson"],
        "r_squared_second_stage": second_stage["r_squared"],
        "inference_note": (
            "This lightweight 2SLS reports HAC/classic covariance from the "
            "second-stage fitted-shock regression. For publication-scale IV "
            "work, compare with a dedicated IV covariance implementation."
        ),
    }


def run_stationarity_test(
    values: list[float] | None = None,
    observations: list[dict[str, Any]] | None = None,
    regression: str = "c",
    autolag: str | None = "AIC",
    maxlag: int | None = None,
) -> dict[str, Any]:
    """Run an Augmented Dickey-Fuller unit-root test when statsmodels is installed."""
    if values is None:
        if observations is None:
            raise ValueError("Provide either values or observations.")
        values = [
            float(row["value"])
            for row in clean_observations(observations)
            if row.get("value") is not None
        ]
    series = [float(value) for value in values if value is not None]
    if len(series) < 8:
        raise ValueError("ADF stationarity test requires at least 8 non-missing observations.")

    try:
        from statsmodels.tsa.stattools import adfuller  # type: ignore
    except Exception as exc:  # pragma: no cover - depends on optional environment
        return {
            "status": "unavailable",
            "test": "augmented_dickey_fuller",
            "engine": "statsmodels",
            "nobs_input": len(series),
            "error": str(exc),
            "install": 'python -m pip install -e ".[econometrics]"',
            "interpretation": (
                "ADF requires the optional statsmodels engine. Transform levels to growth "
                "rates or differences when unit-root risk cannot be tested."
            ),
        }

    result = adfuller(series, maxlag=maxlag, regression=regression, autolag=autolag)
    statistic, p_value, used_lag, nobs, critical_values = result[:5]
    icbest = result[5] if len(result) > 5 else None
    conclusion = (
        "reject_unit_root_at_5_percent"
        if p_value < 0.05
        else "fail_to_reject_unit_root_at_5_percent"
    )
    return {
        "status": "estimated",
        "test": "augmented_dickey_fuller",
        "engine": "statsmodels",
        "null_hypothesis": "unit_root_nonstationary",
        "regression": regression,
        "autolag": autolag,
        "maxlag": maxlag,
        "adf_statistic": float(statistic),
        "p_value": float(p_value),
        "used_lag": int(used_lag),
        "nobs": int(nobs),
        "critical_values": {key: float(value) for key, value in critical_values.items()},
        "icbest": None if icbest is None else float(icbest),
        "conclusion": conclusion,
        "interpretation": (
            "Rejecting the unit-root null supports stationarity for this test "
            "specification; failure to reject is a warning against level-on-level "
            "time-series regressions without transformations or cointegration design."
        ),
    }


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
    """Estimate a compact two-way fixed-effects panel model with clustered SEs."""
    if not rows:
        raise ValueError("Panel regression requires at least one row.")
    if not x_columns:
        raise ValueError("Panel regression requires at least one x column.")

    usable_rows = []
    required_columns = [y_column, entity_column, time_column, *x_columns]
    if cluster_column:
        required_columns.append(cluster_column)
    for row in rows:
        if all(column in row and row[column] is not None for column in required_columns):
            usable_rows.append(row)
    if not usable_rows:
        raise ValueError("No complete panel rows are available for estimation.")

    entities = sorted({str(row[entity_column]) for row in usable_rows})
    times = sorted({str(row[time_column]) for row in usable_rows})
    entity_baseline = entities[0] if entities else None
    time_baseline = times[0] if times else None
    entity_effects = entities[1:] if add_entity_effects else []
    time_effects = times[1:] if add_time_effects else []

    names = ["intercept", *x_columns]
    names.extend(f"entity_fe:{value}" for value in entity_effects)
    names.extend(f"time_fe:{value}" for value in time_effects)
    design = []
    y_values = []
    cluster_ids = []
    effective_cluster_column = cluster_column or entity_column
    for row in usable_rows:
        entity_value = str(row[entity_column])
        time_value = str(row[time_column])
        design_row = [1.0]
        design_row.extend(float(row[column]) for column in x_columns)
        design_row.extend(1.0 if entity_value == value else 0.0 for value in entity_effects)
        design_row.extend(1.0 if time_value == value else 0.0 for value in time_effects)
        design.append(design_row)
        y_values.append(float(row[y_column]))
        cluster_ids.append(str(row[effective_cluster_column]))

    model = _run_ols_from_design(
        y_values=y_values,
        design=design,
        names=names,
        covariance_type=covariance_type,
        cluster_ids=cluster_ids,
    )
    model["regressor_columns"] = x_columns
    model["fixed_effects"] = {
        "entity": {
            "enabled": add_entity_effects,
            "column": entity_column,
            "baseline": entity_baseline,
            "levels": entities,
        },
        "time": {
            "enabled": add_time_effects,
            "column": time_column,
            "baseline": time_baseline,
            "levels": times,
        },
    }
    model["cluster_column"] = (
        effective_cluster_column if model["covariance_type"] == "clustered" else None
    )
    model["main_coefficients"] = {
        column: model["coefficients"][column]
        for column in x_columns
    }
    return model
