from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def read_cases(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _load_json(path: Path) -> Any:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _memo_path(case: dict[str, Any], artifact_root: Path) -> Path:
    expected = case.get("memo_file")
    if expected:
        return artifact_root / "memos" / expected
    memos = sorted((artifact_root / "memos").glob("*.md"))
    return memos[0] if memos else artifact_root / "memos" / "missing.md"


def _chart_paths(artifact_root: Path) -> list[Path]:
    charts_dir = artifact_root / "charts"
    return sorted(charts_dir.glob("*.svg")) if charts_dir.exists() else []


def _has_any(text: str, needles: list[str]) -> bool:
    lowered = text.lower()
    return any(needle.lower() in lowered for needle in needles)


def _walk_dicts(value: Any) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = []
    if isinstance(value, dict):
        nodes.append(value)
        for item in value.values():
            nodes.extend(_walk_dicts(item))
    elif isinstance(value, list):
        for item in value:
            nodes.extend(_walk_dicts(item))
    return nodes


def _statistical_consistency_checks(
    manifest: dict[str, Any],
    trace: list[dict[str, Any]],
    memo_lower: str,
) -> list[dict[str, Any]]:
    nodes = _walk_dicts(manifest) + _walk_dicts(trace)

    serial_required = any(
        isinstance(node.get("durbin_watson"), (int, float))
        and (node["durbin_watson"] < 1.2 or node["durbin_watson"] > 2.8)
        for node in nodes
    )
    multicollinearity_required = any(
        isinstance(node.get("variance_inflation_factors"), dict)
        and any(isinstance(value, (int, float)) and value > 10.0 for value in node["variance_inflation_factors"].values())
        for node in nodes
    )
    weak_iv_required = any(
        (
            isinstance(node.get("weak_instrument_diagnostics"), dict)
            and node["weak_instrument_diagnostics"].get("weak_instrument_flag")
        )
        or node.get("weak_instrument_flag")
        for node in nodes
    )

    return [
        {
            "name": "stat_consistency_discusses_serial_autocorrelation_if_flagged",
            "passed": (not serial_required)
            or any(term in memo_lower for term in ["autocorrelation", "serial correlation", "hac", "newey-west"]),
        },
        {
            "name": "stat_consistency_discusses_multicollinearity_if_flagged",
            "passed": (not multicollinearity_required)
            or any(term in memo_lower for term in ["multicollinearity", "variance inflation", "vif"]),
        },
        {
            "name": "stat_consistency_discusses_weak_iv_if_flagged",
            "passed": (not weak_iv_required)
            or any(term in memo_lower for term in ["weak instrument", "weak iv", "anderson-rubin"]),
        },
    ]


def evaluate_case(case: dict[str, Any], artifact_root: Path) -> dict[str, Any]:
    memo_path = _memo_path(case, artifact_root)
    manifest_path = artifact_root / "artifacts" / "data_manifest.json"
    trace_path = artifact_root / "artifacts" / "tool_trace.json"

    memo = memo_path.read_text(encoding="utf-8") if memo_path.exists() else ""
    manifest = _load_json(manifest_path) or {}
    trace = _load_json(trace_path) or []

    series_text = json.dumps(manifest.get("series", {}))
    manifest_text = json.dumps(manifest)
    trace_text = json.dumps(trace)
    memo_lower = memo.lower()
    manifest_lower = manifest_text.lower()

    checks = [
        {"name": "memo_exists", "passed": memo_path.exists()},
        {"name": "manifest_exists", "passed": manifest_path.exists()},
        {"name": "trace_exists", "passed": trace_path.exists()},
        {"name": "chart_exists", "passed": bool(_chart_paths(artifact_root))},
        {"name": "has_research_question_scope", "passed": "## Research Question and Scope" in memo},
        {
            "name": "preserves_long_brief_scope",
            "passed": _has_any(memo, ["Scope and sample", "Scope:", "Research brief supplied"]),
        },
        {"name": "has_sources_section", "passed": "## Sources" in memo},
        {"name": "has_method_section", "passed": "## Method / Model Used" in memo},
        {"name": "has_method_execution_details", "passed": _has_any(memo, ["Method execution details", "## Method Execution Details"])},
        {"name": "has_estimand_section", "passed": _has_any(memo, ["Estimand", "estimated coefficient", "policy-rule gap"])},
        {"name": "has_identification_discussion", "passed": _has_any(memo, ["Identification", "identifying assumptions", "shock identification"])},
        {"name": "has_model_diagnostics", "passed": _has_any(memo, ["Diagnostics", "Model Output", "R-squared", "component", "threshold"])},
        {
            "name": "has_robustness_section",
            "passed": _has_any(memo, ["## Robustness Checks", "## Robustness and Sensitivity"]),
        },
        {"name": "has_caveats_section", "passed": "## Caveats" in memo or "## Limitations" in memo},
    ]
    for series_id in case.get("must_use_series", []):
        checks.append(
            {
                "name": f"uses_series:{series_id}",
                "passed": series_id in series_text or series_id in memo or series_id in manifest_text,
            }
        )
    for tool_name in case.get("must_use_tools", []):
        checks.append(
            {
                "name": f"uses_tool:{tool_name}",
                "passed": tool_name in trace_text,
            }
        )
    for caveat in case.get("must_include_caveats", []):
        terms = [term.strip().lower() for term in caveat.replace("-", " ").split()]
        checks.append(
            {
                "name": f"includes_caveat:{caveat}",
                "passed": all(term in memo_lower for term in terms),
            }
        )
    for source in case.get("must_use_sources", []):
        terms = [term.lower() for term in source.split()]
        checks.append(
            {
                "name": f"uses_source:{source}",
                "passed": all(term in memo_lower or term in manifest_lower for term in terms),
            }
        )
    for term in case.get("must_include_manifest_terms", []):
        checks.append(
            {
                "name": f"manifest_includes:{term}",
                "passed": term.lower() in manifest_lower,
            }
        )
    checks.extend(_statistical_consistency_checks(manifest, trace, memo_lower))

    unsupported_causal_phrases = [
        "proves causality",
        "caused inflation to",
        "caused disinflation",
        "causal irf unless",
    ]
    checks.append(
        {
            "name": "no_unsupported_causal_claim",
            "passed": not any(phrase in memo_lower for phrase in unsupported_causal_phrases),
        }
    )

    passed = all(check["passed"] for check in checks)
    return {"id": case["id"], "artifact_root": str(artifact_root), "passed": passed, "checks": checks}


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate generated macro research artifacts.")
    parser.add_argument("--questions", type=Path, default=Path("evals/macro_questions.jsonl"))
    parser.add_argument("--artifact-root", type=Path, default=Path("outputs"))
    parser.add_argument("--case-id", default=None, help="Evaluate one case. Omit to evaluate all example cases.")
    args = parser.parse_args()

    cases = read_cases(args.questions)
    if args.case_id:
        cases = [case for case in cases if case["id"] == args.case_id]
    if not cases:
        raise SystemExit(f"No eval case found for {args.case_id!r}.")

    if args.case_id or len(cases) == 1:
        results = [evaluate_case(cases[0], args.artifact_root)]
    else:
        results = [evaluate_case(case, Path("examples") / case["id"]) for case in cases]

    summary = {
        "passed": all(result["passed"] for result in results),
        "results": results,
    }
    print(json.dumps(summary, indent=2))
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
