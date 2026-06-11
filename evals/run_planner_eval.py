from __future__ import annotations

import json
from pathlib import Path

from econ_mcp_server.workflows import plan_research

CASES_PATH = Path(__file__).with_name("planner_task_cases.jsonl")


def load_cases() -> list[dict[str, str]]:
    return [
        json.loads(line)
        for line in CASES_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main() -> None:
    rows = []
    passed = 0
    cases = load_cases()
    for case in cases:
        plan = plan_research(case["question"])
        ok = (
            plan.task_type == case["expected_task_type"]
            and plan.case_id == case["expected_case_id"]
            and bool(plan.suggested_methods)
            and bool(plan.planner_notes)
        )
        passed += int(ok)
        rows.append(
            {
                "id": case["id"],
                "ok": ok,
                "expected_task_type": case["expected_task_type"],
                "actual_task_type": plan.task_type,
                "expected_case_id": case["expected_case_id"],
                "actual_case_id": plan.case_id,
                "suggested_methods": plan.suggested_methods,
            }
        )

    print(json.dumps({"passed": passed, "total": len(cases), "cases": rows}, indent=2))
    if passed != len(cases):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
