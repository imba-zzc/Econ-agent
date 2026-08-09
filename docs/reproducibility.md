# Reproducibility and Run Integrity

Macro AI Lab separates research judgment from deterministic execution and now
records a machine-verifiable boundary around every completed workflow.

## Generated Contract

`run_workflow` writes these primary outputs:

```text
output-directory/
  memos/*.md
  charts/*.svg
  artifacts/data_manifest.json
  artifacts/tool_trace.json
  artifacts/run_manifest.json
```

The run manifest records:

- the full question rather than a shortened prompt
- requested and selected workflow cases
- observation window, requested live mode, effective data mode, strict-live
  setting, and workflow options
- project and Python versions plus the operating-system fingerprint
- Git revision, repository dirty state, and a content fingerprint of changed
  execution/configuration files, when Git is available
- relative path, media type, byte size, and SHA-256 digest for every primary
  artifact
- a stable `run_id` derived from the request hash, artifact hashes, and source
  revision

The timestamp is deliberately excluded from the `run_id`. Running identical
code with identical inputs and producing identical artifacts therefore yields
the same ID even though `created_at` changes.

## Verification

Verify from the command line:

```powershell
python scripts\verify_research_run.py outputs\artifacts\run_manifest.json
```

An MCP client can call `verify_research_run` with the same path. The schema and
integrity verifier are also included in the aggregate artifact check:

```powershell
python scripts\validate_artifact_schemas.py --artifact-root outputs
```

Verification fails if an artifact is missing, changes byte size or content,
escapes the recorded run directory, or if the request hash or run ID has been
edited inconsistently.

## Security Boundary

The manifest records credential readiness only through the separate data-source
catalog. It never serializes environment variables, API keys, model secrets, or
cache payloads. Hash verification establishes file integrity and lineage; it
does not establish the truth of the economic interpretation or the validity of
causal identification. Those remain covered by the memo rubric, method
diagnostics, robustness checks, and human review.

## Data-Source Discovery

Use the `macro://catalog/data-sources` resource or `list_data_sources` tool before
planning a live run. The catalog distinguishes public/offline sources from
credential-gated sources, identifies vintage support, and lists the relevant
MCP tools without exposing credential values.
