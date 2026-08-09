from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping
from uuid import uuid4

from . import __version__


RUN_MANIFEST_FILENAME = "run_manifest.json"
_ARTIFACT_ROLES = ("memo", "chart", "manifest", "trace")
_REPRODUCIBILITY_PATHS = (
    "src",
    "app",
    "config",
    "skills",
    "schemas",
    "scripts",
    "evals",
    "pyproject.toml",
)


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _atomic_write_json(path: Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        temporary.write_text(
            json.dumps(value, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _media_type(path: Path) -> str:
    return {
        ".json": "application/json",
        ".md": "text/markdown",
        ".svg": "image/svg+xml",
        ".csv": "text/csv",
        ".txt": "text/plain",
    }.get(path.suffix.lower(), "application/octet-stream")


def _source_control_state(
    repo_root: Path | None,
    excluded_root: Path | None = None,
) -> dict[str, Any]:
    if repo_root is None:
        repo_root = Path(__file__).resolve().parents[2]
    if not repo_root.joinpath(".git").exists():
        return {"available": False}
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return {"available": False}
    dirty = bool(status.strip())
    state = {"available": True, "revision": revision, "dirty": dirty}
    if dirty:
        try:
            diff = subprocess.run(
                [
                    "git",
                    "diff",
                    "--binary",
                    "--no-ext-diff",
                    "HEAD",
                    "--",
                    *_REPRODUCIBILITY_PATHS,
                ],
                cwd=repo_root,
                check=True,
                capture_output=True,
                timeout=10,
            ).stdout
            untracked_output = subprocess.run(
                ["git", "ls-files", "--others", "--exclude-standard", "-z"],
                cwd=repo_root,
                check=True,
                capture_output=True,
                timeout=10,
            ).stdout
            fingerprint = hashlib.sha256(diff)
            for raw_relative in sorted(filter(None, untracked_output.split(b"\0"))):
                relative = raw_relative.decode("utf-8", errors="surrogateescape")
                top_level = relative.replace("\\", "/").split("/", 1)[0]
                if top_level not in _REPRODUCIBILITY_PATHS:
                    continue
                candidate = repo_root.joinpath(relative)
                if candidate.is_symlink() or not candidate.is_file():
                    continue
                if excluded_root is not None and candidate.resolve().is_relative_to(excluded_root):
                    continue
                fingerprint.update(b"\0path\0")
                fingerprint.update(raw_relative)
                fingerprint.update(b"\0content\0")
                with candidate.open("rb") as handle:
                    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                        fingerprint.update(chunk)
            state["execution_tree_sha256"] = fingerprint.hexdigest()
        except (OSError, subprocess.SubprocessError):
            state["execution_tree_sha256"] = None
    return state


def _artifact_entry(role: str, path: Path, output_root: Path) -> dict[str, Any]:
    resolved = path.resolve()
    try:
        relative_path = resolved.relative_to(output_root).as_posix()
    except ValueError as exc:
        raise ValueError(f"artifact is outside the workflow output directory: {resolved}") from exc
    return {
        "role": role,
        "path": relative_path,
        "media_type": _media_type(resolved),
        "bytes": resolved.stat().st_size,
        "sha256": sha256_file(resolved),
    }


def build_run_manifest(
    *,
    result: Mapping[str, Any],
    output_dir: Path | str,
    question: str,
    requested_case_id: str | None,
    start: str,
    end: str,
    live_requested: bool,
    strict_live: bool,
    workflow_options: Mapping[str, Any] | None = None,
    data_strategy: Mapping[str, Any] | None = None,
    repo_root: Path | None = None,
    created_at: datetime | None = None,
) -> dict[str, Any]:
    """Build a content-addressed record for one completed research workflow."""

    output_root = Path(output_dir).resolve()
    artifacts = []
    for role in _ARTIFACT_ROLES:
        raw_path = result.get(role)
        if not isinstance(raw_path, str):
            raise ValueError(f"workflow result is missing artifact path: {role}")
        artifact_path = Path(raw_path)
        if not artifact_path.is_absolute():
            artifact_path = artifact_path.resolve()
        if not artifact_path.is_file():
            raise FileNotFoundError(f"workflow artifact does not exist: {artifact_path}")
        artifacts.append(_artifact_entry(role, artifact_path, output_root))

    request = {
        "question": question,
        "requested_case_id": requested_case_id,
        "selected_case_id": result.get("case_id"),
        "observation_start": start,
        "observation_end": end,
        "live_requested": live_requested,
        "effective_mode": result.get("mode"),
        "strict_live": strict_live,
        "workflow_options": dict(workflow_options or {}),
        "data_strategy": dict(data_strategy or {}),
    }
    request_sha256 = _sha256_bytes(_canonical_json(request).encode("utf-8"))
    source_control = _source_control_state(repo_root, excluded_root=output_root)
    identity = {
        "request_sha256": request_sha256,
        "artifacts": [{"role": item["role"], "sha256": item["sha256"]} for item in artifacts],
        "source_state": {
            "revision": source_control.get("revision"),
            "execution_tree_sha256": source_control.get("execution_tree_sha256"),
        },
    }
    run_id = _sha256_bytes(_canonical_json(identity).encode("utf-8"))[:24]
    timestamp = created_at or datetime.now(timezone.utc)

    return {
        "schema_version": "1.0.0",
        "run_id": run_id,
        "created_at": timestamp.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "request": request,
        "request_sha256": request_sha256,
        "artifacts": artifacts,
        "integrity": {"algorithm": "sha256", "artifact_count": len(artifacts)},
        "runtime": {
            "project": "macro-ai-lab",
            "project_version": __version__,
            "python_version": platform.python_version(),
            "python_implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "byte_order": sys.byteorder,
        },
        "source_control": source_control,
    }


def finalize_workflow_run(
    *,
    result: dict[str, Any],
    output_dir: Path | str,
    question: str,
    requested_case_id: str | None,
    start: str,
    end: str,
    live_requested: bool,
    strict_live: bool,
    workflow_options: Mapping[str, Any] | None = None,
    data_strategy: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    manifest = build_run_manifest(
        result=result,
        output_dir=output_dir,
        question=question,
        requested_case_id=requested_case_id,
        start=start,
        end=end,
        live_requested=live_requested,
        strict_live=strict_live,
        workflow_options=workflow_options,
        data_strategy=data_strategy,
    )
    path = Path(output_dir).resolve().joinpath("artifacts", RUN_MANIFEST_FILENAME)
    _atomic_write_json(path, manifest)
    return {**result, "run_manifest": str(path), "run_id": manifest["run_id"]}


def verify_run_manifest(path: Path | str) -> dict[str, Any]:
    """Verify request and artifact hashes without executing the research workflow."""

    manifest_path = Path(path).resolve()
    try:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"ok": False, "run_id": None, "checked_artifacts": 0, "errors": [str(exc)]}

    if not isinstance(payload, dict):
        return {
            "ok": False,
            "run_id": None,
            "checked_artifacts": 0,
            "errors": ["run manifest root must be an object"],
        }

    errors: list[str] = []
    request = payload.get("request")
    if isinstance(request, dict):
        actual_request_hash = _sha256_bytes(_canonical_json(request).encode("utf-8"))
        if actual_request_hash != payload.get("request_sha256"):
            errors.append("request_sha256 does not match the recorded request")
    else:
        errors.append("request must be an object")

    output_root = manifest_path.parent.parent.resolve()
    checked = 0
    identity_artifacts = []
    artifact_entries = payload.get("artifacts", [])
    if not isinstance(artifact_entries, list):
        errors.append("artifacts must be an array")
        artifact_entries = []
    for entry in artifact_entries:
        if not isinstance(entry, dict):
            errors.append("artifact entry must be an object")
            continue
        raw_path = entry.get("path")
        role = str(entry.get("role", "unknown"))
        if not isinstance(raw_path, str):
            errors.append(f"{role}: path is missing")
            continue
        artifact_path = Path(raw_path)
        if not artifact_path.is_absolute():
            artifact_path = output_root.joinpath(artifact_path)
        resolved = artifact_path.resolve()
        if not resolved.is_relative_to(output_root):
            errors.append(f"{role}: artifact path escapes the run directory")
            continue
        if not resolved.is_file():
            errors.append(f"{role}: artifact is missing: {raw_path}")
            continue
        checked += 1
        actual_size = resolved.stat().st_size
        actual_hash = sha256_file(resolved)
        if actual_size != entry.get("bytes"):
            errors.append(f"{role}: byte size mismatch")
        if actual_hash != entry.get("sha256"):
            errors.append(f"{role}: sha256 mismatch")
        identity_artifacts.append({"role": role, "sha256": entry.get("sha256")})

    source_control = payload.get("source_control", {})
    if not isinstance(source_control, dict):
        errors.append("source_control must be an object")
        source_control = {}
    identity = {
        "request_sha256": payload.get("request_sha256"),
        "artifacts": identity_artifacts,
        "source_state": {
            "revision": source_control.get("revision"),
            "execution_tree_sha256": source_control.get("execution_tree_sha256"),
        },
    }
    expected_run_id = _sha256_bytes(_canonical_json(identity).encode("utf-8"))[:24]
    if expected_run_id != payload.get("run_id"):
        errors.append("run_id does not match the recorded request, artifacts, and source revision")

    return {
        "ok": not errors,
        "run_id": payload.get("run_id"),
        "checked_artifacts": checked,
        "errors": errors,
    }
