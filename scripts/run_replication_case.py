from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from econ_mcp_server.workflows import run_workflow


MONETARY_TRANSMISSION_BRIEF = """Research objective: Replication-grade monetary transmission scaffold.

Scope and sample: Use a fixed U.S. sample window from 2021-01-01 to 2025-12-31.
Use FEDFUNDS, MPHFISURP, GDPC1, UNRATE, BAA10Y, and TOTLL. Treat MPHFISURP as
an illustrative high-frequency policy-surprise series unless a validated live
event-window source is supplied.

Method execution details:
1. Convert real GDP to annualized quarter-over-quarter growth.
2. Define the policy shock proxy as the quarterly change in the effective
   federal funds rate.
3. Align outcomes, shock, instrument, and controls on common quarterly dates.
4. Estimate local projections with HAC inference and report horizon-specific
   coefficient paths.
5. Estimate LP-IV using the illustrative policy-surprise instrument and report
   first-stage relevance.
6. Add DSGE and TVP-SVAR diagnostics only as model-based or rolling diagnostic
   benchmarks, not as separate causal identification.

Robustness requirements: record sample size, HAC lag choices, stationarity-test
status, shock-identification caveats, small-sample caveats, and upgrade path to
validated futures/OIS/SOFR event-window surprises.
"""


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_series_table(manifest: dict[str, Any], output_dir: Path) -> Path:
    table_dir = output_dir / "tables"
    table_dir.mkdir(parents=True, exist_ok=True)
    table_path = table_dir / "series_manifest.csv"
    fieldnames = ["series_id", "title", "units", "frequency", "seasonal_adjustment", "provider", "source"]
    with table_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for series_id, metadata in sorted(manifest["series"].items()):
            writer.writerow({"series_id": series_id, **{key: metadata.get(key, "") for key in fieldnames[1:]}})
    return table_path


def _write_robustness_memo(manifest: dict[str, Any], output_dir: Path) -> Path:
    memo_dir = output_dir / "memos"
    memo_dir.mkdir(parents=True, exist_ok=True)
    local_projection = manifest["extra"]["local_projection"]
    horizons = local_projection["horizons"]
    iv_horizons = local_projection["lp_iv_horizons"]
    fallback_count = manifest.get("fallback_count", 0)
    text = f"""# Monetary Transmission Replication Robustness Notes

## Fixed Sample

- Observation window: {manifest.get("observation_start")} to {manifest.get("observation_end")}
- Mode: {manifest.get("mode")}
- Fallback count: {fallback_count}
- Aligned dates: {", ".join(local_projection["aligned_dates"])}

## Estimation Checks

- OLS local-projection horizons estimated: {len(horizons)}
- LP-IV horizons estimated: {len(iv_horizons)}
- HAC lags used by baseline LP: {sorted({row["hac_lags"] for row in horizons})}
- Stationarity test statuses: {json.dumps(local_projection["stationarity_tests"], indent=2)}

## Required Upgrades Before Publication Use

- Replace `MPHFISURP` with validated fed funds futures, OIS, SOFR, or Treasury
  event-window surprises.
- Run lag-length and HAC-window sensitivity.
- Add bootstrap or joint confidence bands across horizons.
- Compare OLS LP, LP-IV, and a small VAR on the same sample.
- Re-run with real-time vintages for variables whose release timing affects the
  policy information set.
"""
    memo_path = memo_dir / "robustness_monetary_transmission.md"
    memo_path.write_text(text, encoding="utf-8")
    return memo_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a fixed-window replication scaffold case.")
    parser.add_argument("--case", choices=["monetary_transmission"], default="monetary_transmission")
    parser.add_argument("--output-dir", type=Path, default=Path("examples/replication_monetary_transmission"))
    parser.add_argument("--start", default="2021-01-01")
    parser.add_argument("--end", default="2025-12-31")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--strict-live", action="store_true")
    args = parser.parse_args()

    result = run_workflow(
        question=MONETARY_TRANSMISSION_BRIEF,
        output_dir=args.output_dir,
        live=args.live,
        start=args.start,
        end=args.end,
        case_id="monetary_policy_transmission_lp",
        strict_live=args.strict_live,
    )
    manifest = _load_json(Path(result["manifest"]))
    series_table = _write_series_table(manifest, args.output_dir)
    robustness_memo = _write_robustness_memo(manifest, args.output_dir)
    print(
        json.dumps(
            {
                "ok": True,
                "case": args.case,
                "result": result,
                "series_table": str(series_table),
                "robustness_memo": str(robustness_memo),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
