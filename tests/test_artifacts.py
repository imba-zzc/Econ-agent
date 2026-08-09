import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from econ_mcp_server.artifacts import save_artifact


class ArtifactTests(unittest.TestCase):
    def test_save_artifact_is_atomic_and_returns_integrity_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"MACRO_AGENT_OUTPUT_DIR": tmp}):
                result = save_artifact("manifests", "example", {"value": 1})

            path = Path(result["path"])
            content = path.read_bytes()
            self.assertEqual(json.loads(content), {"value": 1})
            self.assertEqual(result["bytes"], len(content))
            self.assertEqual(result["sha256"], hashlib.sha256(content).hexdigest())
            self.assertEqual(list(path.parent.glob("*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
