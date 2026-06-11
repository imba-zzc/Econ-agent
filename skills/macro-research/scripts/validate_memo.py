from __future__ import annotations

import argparse
import re
from pathlib import Path

REQUIRED_HEADING_GROUPS = [
    ("Executive Summary",),
    ("Bottom Line",),
    ("Data and Sample", "Data Used"),
    ("Method / Model Used", "Methods / Models Used", "Research Design"),
    ("Method Execution Details", "Method execution details"),
    ("Estimand, Identification, and Diagnostics", "Identification and Inference", "Assumptions and Identification"),
    ("Evidence",),
    ("Interpretation",),
    ("Robustness and Sensitivity", "Robustness Checks"),
    ("Limitations", "Caveats"),
    ("Sources",),
]


def validate(text: str) -> list[str]:
    problems: list[str] = []
    for heading_group in REQUIRED_HEADING_GROUPS:
        if not any(
            re.search(rf"^##\s+{re.escape(heading)}\s*$", text, flags=re.MULTILINE)
            for heading in heading_group
        ):
            problems.append(f"Missing heading: {' or '.join(heading_group)}")

    lowered = text.lower()
    if not re.search(r"\b[A-Z][A-Z0-9]{2,}\b", text):
        problems.append("No likely economic series IDs found.")

    if "estimand" not in lowered and "diagnostic object" not in lowered and "policy-rule gap" not in lowered:
        problems.append("Missing estimand or diagnostic-object language.")

    if "identification" not in lowered and "identifying assumptions" not in lowered:
        problems.append("Missing identification discussion.")

    if "diagnostic" not in lowered and "r-squared" not in lowered and "component" not in lowered:
        problems.append("Missing model diagnostics.")

    if "correlation" in lowered and "caus" not in lowered:
        problems.append("Mentions correlation without an explicit causality caveat.")

    if "download" not in lowered and "vintage" not in lowered:
        problems.append("Missing download date or vintage date language.")

    return problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("memo", type=Path)
    args = parser.parse_args()

    text = args.memo.read_text(encoding="utf-8")
    problems = validate(text)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
