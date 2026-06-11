from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _close(left: Any, right: Any, tolerance: float = 1e-9) -> bool:
    if left is None or right is None:
        return left is right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return math.isclose(float(left), float(right), rel_tol=tolerance, abs_tol=tolerance)
    return left == right


def _check_equal(checks: list[dict[str, Any]], name: str, actual: Any, expected: Any) -> None:
    checks.append(
        {
            "name": name,
            "passed": _close(actual, expected),
            "actual": actual,
            "expected": expected,
        }
    )


def _events_by_tool(trace: list[dict[str, Any]], tool: str) -> list[dict[str, Any]]:
    return [event for event in trace if event.get("tool") == tool]


def _evaluate_inflation(artifact_root: Path) -> list[dict[str, Any]]:
    manifest = _load(artifact_root / "artifacts" / "data_manifest.json")
    trace = _load(artifact_root / "artifacts" / "tool_trace.json")
    checks: list[dict[str, Any]] = []

    nkpc_trace = next(event for event in trace if event.get("tool") == "nkpc_pressure_decomposition")
    nkpc_manifest = manifest["extra"]["nkpc_pressure_decomposition"]
    _check_equal(checks, "nkpc_pressure_matches_trace", nkpc_manifest["nkpc_pressure"], nkpc_trace["result"]["nkpc_pressure"])
    _check_equal(checks, "nkpc_residual_matches_trace", nkpc_manifest["residual"], nkpc_trace["result"]["residual"])

    estimate_trace = next(event for event in trace if event.get("tool") == "estimate_nkpc_parameters")
    estimate_manifest = manifest["extra"]["estimated_nkpc_parameters"]
    _check_equal(checks, "nkpc_estimate_nobs_matches_trace", estimate_manifest["nobs"], estimate_trace["result"]["nobs"])
    _check_equal(
        checks,
        "nkpc_beta_matches_trace",
        estimate_manifest["parameter_estimates"]["beta_expectations"],
        estimate_trace["result"]["parameter_estimates"]["beta_expectations"],
    )
    _check_equal(
        checks,
        "nkpc_covariance_type_matches_trace",
        estimate_manifest["model"]["covariance_type"],
        estimate_trace["result"]["model"]["covariance_type"],
    )
    return checks


def _evaluate_transmission(artifact_root: Path) -> list[dict[str, Any]]:
    manifest = _load(artifact_root / "artifacts" / "data_manifest.json")
    trace = _load(artifact_root / "artifacts" / "tool_trace.json")
    lp = manifest["extra"]["local_projection"]
    checks: list[dict[str, Any]] = []

    horizons = {row["horizon"]: row for row in lp["horizons"]}
    for event in _events_by_tool(trace, "run_ols"):
        if event.get("status") != "ok":
            continue
        row = horizons[event["horizon"]]
        _check_equal(checks, f"lp_h{event['horizon']}_beta", row["beta_policy_shock"], event["coefficient_policy_shock"])
        _check_equal(checks, f"lp_h{event['horizon']}_se", row["standard_error_policy_shock"], event["standard_error_policy_shock"])
        _check_equal(checks, f"lp_h{event['horizon']}_ci", row["ci95_policy_shock"], event["ci95_policy_shock"])
        _check_equal(checks, f"lp_h{event['horizon']}_nobs", row["nobs"], event["nobs"])
        _check_equal(checks, f"lp_h{event['horizon']}_df", row["degrees_of_freedom"], event["degrees_of_freedom"])
        _check_equal(checks, f"lp_h{event['horizon']}_covariance", row["covariance_type"], event["covariance_type"])
        _check_equal(checks, f"lp_h{event['horizon']}_hac_lags", row["hac_lags"], event["hac_lags"])
        _check_equal(checks, f"lp_h{event['horizon']}_dw", row["durbin_watson"], event["durbin_watson"])
        _check_equal(checks, f"lp_h{event['horizon']}_r2", row["r_squared"], event["r_squared"])
        _check_equal(checks, f"lp_h{event['horizon']}_solver", row["linear_solver"], event["linear_solver"])
        _check_equal(checks, f"lp_h{event['horizon']}_condition_number", row["condition_number"], event["condition_number"])
        _check_equal(checks, f"lp_h{event['horizon']}_vif", row["variance_inflation_factors"], event["variance_inflation_factors"])

    iv_horizons = {row["horizon"]: row for row in lp["lp_iv_horizons"]}
    for event in _events_by_tool(trace, "local_projection_iv_irf"):
        if event.get("status") != "ok":
            continue
        row = iv_horizons[event["horizon"]]
        _check_equal(checks, f"lp_iv_h{event['horizon']}_beta", row["beta_iv"], event["coefficient_iv"])
        _check_equal(checks, f"lp_iv_h{event['horizon']}_se", row["standard_error_iv"], event["standard_error_iv"])
        _check_equal(checks, f"lp_iv_h{event['horizon']}_first_stage_f", row["first_stage_f_statistic"], event["first_stage_f_statistic"])
        _check_equal(checks, f"lp_iv_h{event['horizon']}_first_stage_f_p", row["first_stage_f_p_value"], event["first_stage_f_p_value"])
        _check_equal(checks, f"lp_iv_h{event['horizon']}_weak_iv_flag", row["weak_instrument_diagnostics"]["weak_instrument_flag"], event["weak_instrument_flag"])
        _check_equal(checks, f"lp_iv_h{event['horizon']}_ar_p", row["anderson_rubin_test"]["p_value"], event["anderson_rubin_p_value"])
        _check_equal(checks, f"lp_iv_h{event['horizon']}_covariance", row["covariance_type"], event["covariance_type"])
        _check_equal(checks, f"lp_iv_h{event['horizon']}_hac_lags", row["hac_lags"], event["hac_lags"])
        _check_equal(checks, f"lp_iv_h{event['horizon']}_dw", row["durbin_watson"], event["durbin_watson"])

    _check_equal(
        checks,
        "lp_iv_joint_bands_match_full_result",
        lp["joint_confidence_bands"],
        lp["lp_iv_full_result"]["joint_confidence_bands"],
    )
    joint_event = next(event for event in trace if event.get("tool") == "local_projection_iv_joint_confidence_bands")
    _check_equal(checks, "lp_iv_joint_band_status", lp["joint_confidence_bands"]["status"], joint_event["status"])
    _check_equal(checks, "lp_iv_joint_band_successes", lp["joint_confidence_bands"].get("successful_replications"), joint_event.get("successful_replications"))

    textual_event = next(event for event in trace if event.get("tool") == "textual_surprise_local_projection_iv_irf")
    _check_equal(checks, "textual_iv_status_matches_trace", lp["textual_surprise_iv"]["status"], "estimated" if textual_event.get("status") == "ok" else "error")
    if textual_event.get("status") == "ok":
        _check_equal(checks, "textual_iv_horizon_count", len(lp["textual_surprise_iv"]["horizons"]), textual_event["horizons"])
    _check_equal(
        checks,
        "textual_surprise_series_rows",
        len(lp["textual_policy_surprise"]["surprise_series"]),
        next(event for event in trace if event.get("tool") == "textual_policy_surprise")["surprise_series_rows"],
    )

    channel_trace = next(event for event in trace if event.get("tool") == "transmission_channel_diagnostics")
    _check_equal(
        checks,
        "channel_latest_credit_spread",
        lp["transmission_channel_diagnostics"]["hank_channels"]["financial_accelerator"]["latest_credit_spread"],
        channel_trace["result"]["hank_channels"]["financial_accelerator"]["latest_credit_spread"],
    )

    dsge_trace = next(event for event in trace if event.get("tool") == "structural_nk_dsge_solver")
    dsge_impact = lp["structural_nk_dsge_solver"]["irf"][0]
    _check_equal(checks, "dsge_impact_output_gap", dsge_impact["output_gap"], dsge_trace["impact_irf"]["output_gap"])
    _check_equal(checks, "dsge_impact_inflation", dsge_impact["inflation"], dsge_trace["impact_irf"]["inflation"])
    _check_equal(checks, "dsge_determinacy_metric", lp["structural_nk_dsge_solver"]["determinacy"]["taylor_principle_metric"], dsge_trace["determinacy"]["taylor_principle_metric"])
    _check_equal(checks, "dsge_qz_status", lp["structural_nk_dsge_solver"]["qz_diagnostics"]["status"], dsge_trace["qz_status"])
    _check_equal(checks, "dsge_qz_bk_condition", lp["structural_nk_dsge_solver"]["qz_diagnostics"].get("bk_condition_satisfied"), dsge_trace["qz_bk_condition_satisfied"])
    checks.append(
        {
            "name": "statistical_consistency_present",
            "passed": "statistical_consistency" in lp,
            "actual": sorted(lp.get("statistical_consistency", {}).keys()),
            "expected": "statistical_consistency summary in manifest",
        }
    )
    return checks


def evaluate_numeric_cases(examples_root: Path = Path("examples")) -> list[dict[str, Any]]:
    cases = {
        "inflation_disinflation_2022": _evaluate_inflation,
        "monetary_policy_transmission_lp": _evaluate_transmission,
    }
    results = []
    for case_id, evaluator in cases.items():
        artifact_root = examples_root / case_id
        checks = evaluator(artifact_root)
        results.append(
            {
                "id": case_id,
                "passed": all(check["passed"] for check in checks),
                "checks": checks,
            }
        )
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate numeric consistency inside generated macro artifacts.")
    parser.add_argument("--examples-root", type=Path, default=Path("examples"))
    args = parser.parse_args()

    results = evaluate_numeric_cases(args.examples_root)
    summary = {"passed": all(result["passed"] for result in results), "results": results}
    print(json.dumps(summary, indent=2))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
