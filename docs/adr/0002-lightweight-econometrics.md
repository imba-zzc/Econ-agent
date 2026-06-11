# ADR 0002: Lightweight Econometrics In The Core Package

## Status

Accepted

## Context

The repository exposes small OLS, HAC, 2SLS, stationarity, and panel fixed-effect
tools so that the MCP server can run deterministic examples with minimal setup.
However, macro research-grade inference usually requires specialized packages,
more diagnostics, and careful replication against established implementations.

## Decision

Keep lightweight econometric routines in `econ_mcp_server.transforms` for
transparent demos and agent workflows. Add statsmodels benchmark tests for core
coefficient and standard-error calculations, and document that publication-grade
work should compare against dedicated econometric packages.

## Consequences

- The core demo remains easy to inspect and run.
- Unit tests now protect against silent drift in OLS/HAC/2SLS/panel-FE behavior.
- The project does not claim to replace statsmodels, linearmodels, Dynare, or
  specialized macro toolchains.
- Advanced methods such as proxy SVAR, DSGE estimation, HANK, and sequence-space
  solvers remain upgrade paths unless explicitly implemented and validated.
