import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator

from econ_mcp_server.provenance import (
    build_run_manifest,
    finalize_workflow_run,
    verify_run_manifest,
)


class ProvenanceTests(unittest.TestCase):
    def _completed_run(self, root: Path) -> dict[str, str]:
        folders = {name: root / name for name in ("memos", "charts", "artifacts")}
        for folder in folders.values():
            folder.mkdir(parents=True, exist_ok=True)
        paths = {
            "memo": folders["memos"] / "memo.md",
            "chart": folders["charts"] / "chart.svg",
            "manifest": folders["artifacts"] / "data_manifest.json",
            "trace": folders["artifacts"] / "tool_trace.json",
        }
        paths["memo"].write_text("# Evidence\n", encoding="utf-8")
        paths["chart"].write_text("<svg></svg>\n", encoding="utf-8")
        paths["manifest"].write_text('{"series": {}}\n', encoding="utf-8")
        paths["trace"].write_text('[{"tool": "plan", "status": "ok"}]\n', encoding="utf-8")
        return {key: str(value) for key, value in paths.items()}

    def test_manifest_is_content_addressed_and_verifiable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = {**self._completed_run(root), "case_id": "case", "mode": "offline_sample"}
            kwargs = {
                "result": result,
                "output_dir": root,
                "question": "What happened?",
                "requested_case_id": None,
                "start": "2021-01-01",
                "end": "2025-12-31",
                "live_requested": False,
                "strict_live": False,
                "data_strategy": {"primary_source": "world_bank"},
                "repo_root": root,
            }
            first = build_run_manifest(
                **kwargs,
                created_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
            )
            second = build_run_manifest(
                **kwargs,
                created_at=datetime(2026, 1, 2, tzinfo=timezone.utc),
            )

            self.assertEqual(first["run_id"], second["run_id"])
            self.assertNotEqual(first["created_at"], second["created_at"])
            self.assertEqual(len(first["artifacts"]), 4)
            self.assertTrue(all(len(item["sha256"]) == 64 for item in first["artifacts"]))
            self.assertEqual(first["request"]["data_strategy"]["primary_source"], "world_bank")
            schema = json.loads(
                Path(__file__).resolve().parents[1]
                .joinpath("schemas", "run_manifest.schema.json")
                .read_text(encoding="utf-8")
            )
            self.assertEqual(list(Draft202012Validator(schema).iter_errors(first)), [])

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = {**self._completed_run(root), "case_id": "case", "mode": "offline_sample"}
            completed = finalize_workflow_run(
                result=result,
                output_dir=root,
                question="What happened?",
                requested_case_id="case",
                start="2021-01-01",
                end="2025-12-31",
                live_requested=False,
                strict_live=False,
            )

            verified = verify_run_manifest(completed["run_manifest"])
            self.assertTrue(verified["ok"])
            self.assertEqual(verified["checked_artifacts"], 4)

            Path(result["memo"]).write_text("changed", encoding="utf-8")
            tampered = verify_run_manifest(completed["run_manifest"])
            self.assertFalse(tampered["ok"])
            self.assertTrue(any("memo: sha256 mismatch" in error for error in tampered["errors"]))

    def test_manifest_contains_no_environment_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = {**self._completed_run(root), "case_id": "case", "mode": "offline_sample"}
            completed = finalize_workflow_run(
                result=result,
                output_dir=root,
                question="What happened?",
                requested_case_id=None,
                start="2021-01-01",
                end="2025-12-31",
                live_requested=False,
                strict_live=False,
            )
            payload = json.loads(Path(completed["run_manifest"]).read_text(encoding="utf-8"))

            self.assertNotIn("environment", payload)
            self.assertNotIn("api_key", json.dumps(payload).lower())

    def test_malformed_manifest_returns_errors_instead_of_raising(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "run_manifest.json"
            path.write_text("[]", encoding="utf-8")

            result = verify_run_manifest(path)

            self.assertFalse(result["ok"])
            self.assertIn("root must be an object", result["errors"][0])


if __name__ == "__main__":
    unittest.main()
