from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from econ_mcp_server.provenance import verify_run_manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify a Macro AI Lab research run.")
    parser.add_argument("run_manifest", type=Path, help="Path to artifacts/run_manifest.json")
    args = parser.parse_args()
    result = verify_run_manifest(args.run_manifest)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
