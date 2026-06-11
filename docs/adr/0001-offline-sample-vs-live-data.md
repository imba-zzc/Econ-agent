# ADR 0001: Offline Sample Mode And Live Data Mode

## Status

Accepted

## Context

Macro AI Lab needs to be runnable in interviews, CI, and local demos without API
keys, but credible research workflows also need live data and vintage discipline.
Silent fallback from live APIs to sample data is convenient for demos but risky
for research interpretation.

## Decision

The project keeps offline sample mode as the default deterministic path and
supports live FRED/ALFRED retrieval when credentials are configured. Live runs
record fallback events in `data_manifest.json` through `fallback_count` and
`fallback_events`.

For research-grade runs, users can pass `--strict-live`. In strict-live mode any
failed live retrieval raises an error instead of falling back to sample data.

## Consequences

- CI and demos remain deterministic without credentials.
- Research runs can fail loudly when live data are unavailable.
- Manifests make any fallback visible to reviewers.
- Publication-grade work should use `--strict-live` plus release-vintage checks
  when the historical information set matters.
