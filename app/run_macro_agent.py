from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from econ_mcp_server.data_sources import EconDataError
from econ_mcp_server.workflows import CASES, DEFAULT_QUESTION, run_workflow


def run(
    question: str,
    output_dir: Path,
    live: bool,
    start: str,
    end: str,
    case_id: str | None = None,
    strict_live: bool = False,
    workflow_options: dict[str, object] | None = None,
    live_requested: bool | None = None,
) -> dict[str, object]:
    return run_workflow(
        question=question,
        output_dir=output_dir,
        live=live,
        start=start,
        end=end,
        case_id=case_id,
        strict_live=strict_live,
        workflow_options=workflow_options,
        live_requested=live_requested,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a reproducible macro research workflow.")
    parser.add_argument("question", nargs="?", default=None)
    parser.add_argument("--question-file", type=Path, help="Read a long research brief from a UTF-8 text file.")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--live", action="store_true", help="Use live FRED data when FRED_API_KEY is set.")
    parser.add_argument(
        "--strict-live",
        action="store_true",
        help="Fail instead of falling back to offline sample data during live runs.",
    )
    parser.add_argument("--case-id", choices=sorted(CASES), help="Force a workflow case.")
    parser.add_argument("--start", default="2021-01-01")
    parser.add_argument("--end", default="2025-12-31")
    args = parser.parse_args()

    question = args.question
    if args.question_file:
        file_question = args.question_file.read_text(encoding="utf-8").strip()
        if not file_question:
            parser.error("--question-file is empty")
        if question is None:
            question = file_question
        else:
            question = f"{question.strip()}\n\n{file_question}"
    if question is None:
        question = CASES.get(args.case_id, DEFAULT_QUESTION)

    if args.strict_live and not args.live:
        parser.error("--strict-live requires --live")
    if args.strict_live and not os.environ.get("FRED_API_KEY"):
        parser.error("--strict-live requires FRED_API_KEY")

    live = args.live and bool(os.environ.get("FRED_API_KEY"))
    try:
        result = run(
            question=question,
            output_dir=args.output_dir,
            live=live,
            start=args.start,
            end=args.end,
            case_id=args.case_id,
            strict_live=args.strict_live,
            live_requested=args.live,
        )
    except EconDataError as exc:
        print(f"strict live data retrieval failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
