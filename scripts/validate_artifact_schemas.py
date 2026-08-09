from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


REPO_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = REPO_ROOT / "schemas"
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from econ_mcp_server.provenance import verify_run_manifest


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _artifact_dirs(root: Path) -> list[Path]:
    if (root / "artifacts" / "data_manifest.json").exists():
        return [root / "artifacts"]
    return sorted(
        path
        for path in root.glob("*/artifacts")
        if (path / "data_manifest.json").exists() or (path / "tool_trace.json").exists()
    )


def _validate_json(path: Path, schema_path: Path) -> list[str]:
    payload = _read_json(path)
    schema = _read_json(schema_path)
    validator = Draft202012Validator(schema)
    return [
        f"{path}: {'/'.join(str(part) for part in error.absolute_path) or '<root>'}: {error.message}"
        for error in sorted(validator.iter_errors(payload), key=lambda item: list(item.absolute_path))
    ]


def _walk_dicts(value: Any, path: str = "") -> list[tuple[str, dict[str, Any]]]:
    nodes: list[tuple[str, dict[str, Any]]] = []
    if isinstance(value, dict):
        nodes.append((path or "<root>", value))
        for key, item in value.items():
            nodes.extend(_walk_dicts(item, f"{path}/{key}" if path else str(key)))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            nodes.extend(_walk_dicts(item, f"{path}/{index}" if path else str(index)))
    return nodes


def _validate_statistical_contracts(path: Path, payload: Any) -> list[str]:
    errors: list[str] = []
    for node_path, node in _walk_dicts(payload):
        for key, value in node.items():
            if isinstance(value, float) and not math.isfinite(value):
                errors.append(f"{path}: {node_path}/{key}: numeric value must be finite")
            if key == "durbin_watson" and value is not None:
                if not isinstance(value, (int, float)) or not 0.0 <= float(value) <= 4.0:
                    errors.append(f"{path}: {node_path}/{key}: Durbin-Watson must be between 0 and 4")
            if key in {"degrees_of_freedom", "nobs"} and value is not None:
                minimum = 0 if key == "degrees_of_freedom" else 1
                if not isinstance(value, (int, float)) or float(value) < minimum:
                    errors.append(f"{path}: {node_path}/{key}: must be at least {minimum}")
            if "standard_error" in key and value is not None and not isinstance(value, dict):
                if not isinstance(value, (int, float)) or float(value) < 0:
                    errors.append(f"{path}: {node_path}/{key}: standard errors must be nonnegative")
            if key.endswith("_p_value") or key == "p_value":
                if value is not None and (not isinstance(value, (int, float)) or not 0.0 <= float(value) <= 1.0):
                    errors.append(f"{path}: {node_path}/{key}: p-values must be between 0 and 1")
            if (
                ("ci95" in key or "confidence_interval" in key)
                and value is not None
                and not isinstance(value, dict)
            ):
                if (
                    not isinstance(value, list)
                    or len(value) != 2
                    or any(item is not None and not isinstance(item, (int, float)) for item in value)
                ):
                    errors.append(f"{path}: {node_path}/{key}: confidence intervals must be two numeric bounds")
                elif value[0] is not None and value[1] is not None and float(value[0]) > float(value[1]):
                    errors.append(f"{path}: {node_path}/{key}: lower bound exceeds upper bound")
            if key == "first_stage_f_statistic" and value is not None:
                if not isinstance(value, (int, float)) or float(value) < 0:
                    errors.append(f"{path}: {node_path}/{key}: first-stage F must be nonnegative")

        ar_test = node.get("anderson_rubin_test")
        if isinstance(ar_test, dict) and ar_test.get("status") == "estimated":
            p_value = ar_test.get("p_value")
            if p_value is None or not isinstance(p_value, (int, float)) or not 0.0 <= float(p_value) <= 1.0:
                errors.append(f"{path}: {node_path}/anderson_rubin_test: estimated AR test requires p_value in [0, 1]")
        weak = node.get("weak_instrument_diagnostics")
        if isinstance(weak, dict) and weak.get("weak_instrument_flag") and isinstance(ar_test, dict):
            if ar_test.get("p_value") is None:
                errors.append(f"{path}: {node_path}: weak-IV warning requires Anderson-Rubin p_value")
    return errors


def _validate_consistency(artifact_dir: Path) -> list[str]:
    errors = []
    manifest_path = artifact_dir / "data_manifest.json"
    trace_path = artifact_dir / "tool_trace.json"
    if not manifest_path.exists() or not trace_path.exists():
        return errors

    manifest = _read_json(manifest_path)
    trace = _read_json(trace_path)
    manifest_fallbacks = manifest.get("fallback_events", [])
    trace_fallbacks = [event for event in trace if event.get("status") == "fallback"]
    if manifest.get("fallback_count") != len(manifest_fallbacks):
        errors.append(f"{manifest_path}: fallback_count does not match fallback_events length")
    if len(manifest_fallbacks) != len(trace_fallbacks):
        errors.append(f"{manifest_path}: fallback_events count does not match tool_trace fallback count")
    errors.extend(_validate_statistical_contracts(manifest_path, manifest))
    errors.extend(_validate_statistical_contracts(trace_path, trace))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Macro AI Lab artifact schemas.")
    parser.add_argument(
        "--artifact-root",
        type=Path,
        action="append",
        default=None,
        help="Artifact root to validate. Defaults to examples/.",
    )
    args = parser.parse_args()

    roots = args.artifact_root or [Path("examples")]
    errors = []
    checked = 0
    for root in roots:
        for artifact_dir in _artifact_dirs(root):
            manifest_path = artifact_dir / "data_manifest.json"
            trace_path = artifact_dir / "tool_trace.json"
            if manifest_path.exists():
                errors.extend(_validate_json(manifest_path, SCHEMA_DIR / "data_manifest.schema.json"))
                checked += 1
            if trace_path.exists():
                errors.extend(_validate_json(trace_path, SCHEMA_DIR / "tool_trace.schema.json"))
                checked += 1
            run_manifest_path = artifact_dir / "run_manifest.json"
            if run_manifest_path.exists():
                errors.extend(
                    _validate_json(run_manifest_path, SCHEMA_DIR / "run_manifest.schema.json")
                )
                verification = verify_run_manifest(run_manifest_path)
                errors.extend(f"{run_manifest_path}: {error}" for error in verification["errors"])
                checked += 1
            errors.extend(_validate_consistency(artifact_dir))

    if errors:
        print(json.dumps({"ok": False, "errors": errors}, indent=2))
        return 1
    print(json.dumps({"ok": True, "checked_files": checked}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
