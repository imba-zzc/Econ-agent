# Public Release Checklist

Use this checklist before publishing the repository publicly.

## Repository Metadata

- [ ] Replace any placeholder repository owner/name in badges or links if added.
- [ ] Confirm the project title and description on GitHub.
- [ ] Confirm `LICENSE` matches the intended release policy.
- [ ] Confirm `pyproject.toml` metadata is accurate.

## Demo

- [ ] Enable GitHub Pages in repository settings.
- [ ] Confirm `.github/workflows/pages.yml` deploys successfully.
- [ ] Add the live demo URL to `README.md`.
- [ ] Confirm `demo/index.html` works without local files beyond committed
  `examples/`.

## Validation

- [ ] Confirm GitHub Actions test workflow passes.
- [ ] Confirm `docs/eval_report.md` shows artifact eval and method-selection
  eval results.
- [ ] Confirm planner taxonomy changes are reflected in
  `docs/planner_task_taxonomy.md` and `evals/planner_task_cases.jsonl`.
- [ ] Confirm `docs/method_registry.md` is regenerated after method registry
  changes.

## Data and Credentials

- [ ] Ensure `.env` is not committed.
- [ ] Ensure no generated artifact contains private data.
- [ ] Confirm `.env.example` contains only empty placeholders.
- [ ] Confirm API key instructions state which keys are free and which are
  optional.

## Research Claims

- [ ] Implemented methods are separated from scaffold and reference methods.
- [ ] Causal claims state shocks, instruments, quasi-experimental design, or
  structural restrictions.
- [ ] Forecast claims include validation language.
- [ ] Structural model claims do not imply full HANK/DSGE estimation unless a
  solver is actually connected.
