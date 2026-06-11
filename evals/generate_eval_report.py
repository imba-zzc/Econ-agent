from __future__ import annotations

from collections import Counter
from pathlib import Path

from run_eval import evaluate_case, read_cases
from run_method_selection_eval import load_cases as read_method_selection_cases
from run_method_selection_eval import select_methods
from run_numeric_eval import evaluate_numeric_cases
from run_planner_eval import load_cases as read_planner_cases
from econ_mcp_server.workflows import plan_research


CHECK_LABELS = {
    "memo_exists": "Memo artifact exists",
    "manifest_exists": "Data manifest exists",
    "trace_exists": "Tool trace exists",
    "chart_exists": "Chart artifact exists",
    "has_research_question_scope": "Research question and scope preserved",
    "preserves_long_brief_scope": "Long brief scope retained",
    "has_sources_section": "Sources section",
    "has_method_section": "Method/model section",
    "has_method_execution_details": "Method execution details",
    "has_estimand_section": "Estimand stated",
    "has_identification_discussion": "Identification discussion",
    "has_model_diagnostics": "Model diagnostics",
    "has_robustness_section": "Robustness section",
    "has_caveats_section": "Caveats or limitations section",
    "no_unsupported_causal_claim": "No unsupported causal claim",
}


def _case_title(case_id: str) -> str:
    return case_id.replace("_", " ").title()


def evaluate_method_selection() -> list[dict[str, object]]:
    rows = []
    for case in read_method_selection_cases():
        expected = set(case["expected_methods"])
        selected = set(select_methods(str(case["question"])))
        missing = sorted(expected - selected)
        rows.append(
            {
                "id": case["id"],
                "passed": not missing,
                "expected": sorted(expected),
                "selected": sorted(selected),
                "missing": missing,
            }
        )
    return rows


def evaluate_planner_tasks() -> list[dict[str, object]]:
    rows = []
    for case in read_planner_cases():
        plan = plan_research(case["question"])
        ok = (
            plan.task_type == case["expected_task_type"]
            and plan.case_id == case["expected_case_id"]
            and bool(plan.suggested_methods)
            and bool(plan.planner_notes)
        )
        rows.append(
            {
                "id": case["id"],
                "passed": ok,
                "expected_task_type": case["expected_task_type"],
                "actual_task_type": plan.task_type,
                "expected_case_id": case["expected_case_id"],
                "actual_case_id": plan.case_id,
            }
        )
    return rows


def render_report(
    results: list[dict[str, object]],
    method_results: list[dict[str, object]],
    planner_results: list[dict[str, object]],
    numeric_results: list[dict[str, object]],
) -> str:
    total_checks = sum(len(result["checks"]) for result in results)  # type: ignore[index]
    passed_checks = sum(
        1
        for result in results
        for check in result["checks"]  # type: ignore[index]
        if check["passed"]
    )
    all_passed = all(result["passed"] for result in results)  # type: ignore[index]
    method_passed = sum(1 for result in method_results if result["passed"])
    planner_passed = sum(1 for result in planner_results if result["passed"])
    numeric_total = sum(len(result["checks"]) for result in numeric_results)  # type: ignore[index]
    numeric_passed = sum(
        1
        for result in numeric_results
        for check in result["checks"]  # type: ignore[index]
        if check["passed"]
    )
    all_suites_passed = (
        all_passed
        and method_passed == len(method_results)
        and planner_passed == len(planner_results)
        and numeric_passed == numeric_total
    )
    check_counter: Counter[str] = Counter()
    for result in results:
        for check in result["checks"]:  # type: ignore[index]
            if check["passed"]:
                check_counter[check["name"]] += 1

    lines = [
        "# Macro Research Agent Evaluation Report",
        "",
        "This report evaluates generated research artifacts against agent behavior",
        "requirements: data provenance, tool use, method documentation, robustness,",
        "and causal caution.",
        "",
        "## Summary",
        "",
        f"- Cases evaluated: {len(results)}",
        f"- Checks passed: {passed_checks} / {total_checks}",
        f"- Numeric artifact checks passed: {numeric_passed} / {numeric_total}",
        f"- Method-selection cases passed: {method_passed} / {len(method_results)}",
        f"- Planner task cases passed: {planner_passed} / {len(planner_results)}",
        f"- Overall status: {'PASS' if all_suites_passed else 'FAIL'}",
        "",
        "## Case Results",
        "",
        "| Case | Status | Passed checks | Artifact root |",
        "| --- | --- | ---: | --- |",
    ]

    for result in results:
        checks = result["checks"]  # type: ignore[index]
        passed = sum(1 for check in checks if check["passed"])
        status = "PASS" if result["passed"] else "FAIL"  # type: ignore[index]
        lines.append(
            f"| {_case_title(str(result['id']))} | {status} | {passed} / {len(checks)} | `{result['artifact_root']}` |"
        )

    lines.extend(["", "## Capability Coverage", "", "| Capability | Cases passing |", "| --- | ---: |"])
    for check_name in sorted(check_counter):
        label = CHECK_LABELS.get(check_name, check_name)
        lines.append(f"| {label} | {check_counter[check_name]} / {len(results)} |")

    lines.extend(
        [
            "",
            "## Numeric Artifact Evaluation",
            "",
            "| Case | Status | Passed checks |",
            "| --- | --- | ---: |",
        ]
    )
    for result in numeric_results:
        checks = result["checks"]  # type: ignore[index]
        passed = sum(1 for check in checks if check["passed"])
        status = "PASS" if result["passed"] else "FAIL"  # type: ignore[index]
        lines.append(f"| {_case_title(str(result['id']))} | {status} | {passed} / {len(checks)} |")

    lines.extend(
        [
            "",
            "## Method-Selection Evaluation",
            "",
            "| Case | Status | Expected methods | Selected methods |",
            "| --- | --- | --- | --- |",
        ]
    )
    for result in method_results:
        status = "PASS" if result["passed"] else "FAIL"
        expected = ", ".join(str(value) for value in result["expected"])  # type: ignore[index]
        selected = ", ".join(str(value) for value in result["selected"])  # type: ignore[index]
        lines.append(f"| {_case_title(str(result['id']))} | {status} | `{expected}` | `{selected}` |")

    lines.extend(
        [
            "",
            "## Planner Task Taxonomy Evaluation",
            "",
            "| Case | Status | Expected task type | Actual task type | Routed case |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for result in planner_results:
        status = "PASS" if result["passed"] else "FAIL"
        lines.append(
            "| "
            + " | ".join(
                [
                    _case_title(str(result["id"])),
                    status,
                    f"`{result['expected_task_type']}`",
                    f"`{result['actual_task_type']}`",
                    f"`{result['actual_case_id']}`",
                ]
            )
            + " |"
        )

    lines.extend(["", "## Detailed Checks", ""])
    for result in results:
        lines.extend([f"### {_case_title(str(result['id']))}", "", "| Check | Status |", "| --- | --- |"])
        for check in result["checks"]:  # type: ignore[index]
            label = CHECK_LABELS.get(check["name"], check["name"])
            status = "PASS" if check["passed"] else "FAIL"
            lines.append(f"| {label} | {status} |")
        lines.append("")

    lines.extend(
        [
            "## Interpretation",
            "",
            "The evaluation is intentionally deterministic. It does not grade prose",
            "quality with an LLM; instead, it checks whether the generated artifacts",
            "contain the evidence, provenance, method, and caveat structure expected",
            "from a reproducible macro research agent.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    cases = read_cases(Path("evals/macro_questions.jsonl"))
    results = [evaluate_case(case, Path("examples") / case["id"]) for case in cases]
    method_results = evaluate_method_selection()
    planner_results = evaluate_planner_tasks()
    numeric_results = evaluate_numeric_cases()
    output_path = Path("docs/eval_report.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        render_report(results, method_results, planner_results, numeric_results),
        encoding="utf-8",
    )
    print(f"Wrote {output_path}")
    return (
        0
        if all(result["passed"] for result in results)
        and all(result["passed"] for result in method_results)
        and all(result["passed"] for result in planner_results)
        and all(result["passed"] for result in numeric_results)
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
