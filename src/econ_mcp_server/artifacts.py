from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any


def output_root() -> Path:
    configured = os.environ.get("MACRO_AGENT_OUTPUT_DIR")
    return Path(configured).expanduser().resolve() if configured else Path.cwd().joinpath("outputs")


def _safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip())
    return cleaned.strip("._") or "artifact"


def save_artifact(kind: str, name: str, content: Any) -> dict[str, str]:
    folder = output_root().joinpath(_safe_name(kind))
    folder.mkdir(parents=True, exist_ok=True)

    safe_name = _safe_name(name)
    if isinstance(content, (dict, list)):
        if "." not in safe_name:
            safe_name += ".json"
        body = json.dumps(content, indent=2, ensure_ascii=False)
    else:
        if "." not in safe_name:
            safe_name += ".txt"
        body = str(content)

    path = folder.joinpath(safe_name)
    path.write_text(body, encoding="utf-8")
    return {"path": str(path), "kind": kind, "name": safe_name}

