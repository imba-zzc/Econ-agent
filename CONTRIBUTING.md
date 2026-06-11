# Contributing

Thank you for improving Macro AI Lab. The project is organized around a simple
principle: macroeconomic research artifacts should be reproducible, explicit
about identification, and honest about what is implemented versus scaffolded.

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Validation

Run these checks before opening a pull request:

```powershell
python -m unittest discover -s tests
python evals\run_eval.py
python evals\run_method_selection_eval.py
python evals\run_planner_eval.py
python evals\generate_eval_report.py
```

For demo-page edits, also run:

```powershell
node scripts\check_demo_js.cjs
```

## Research Method Contributions

When adding a method, update:

- `src/econ_mcp_server/research_registry.py`
- `docs/research_methods.md`
- `docs/frontier_methods.md`
- `docs/method_registry.md`
- Any relevant tests or eval cases

Each method should state:

- Use case
- Implementation status: `implemented`, `scaffold`, or `reference`
- Required data
- Identification assumptions
- Next implementation step
- Source links

## Artifact Contributions

Generated examples under `examples/` are committed as stable demonstration
artifacts. Local scratch outputs should go under `outputs/`, which is ignored by
Git.

## Pull Request Checklist

- [ ] The change keeps implemented, scaffolded, and reference methods clearly separated.
- [ ] Reports avoid unsupported causal or structural claims.
- [ ] New public-facing docs are understandable without reading source code.
- [ ] Tests and evals pass locally.
- [ ] API credentials are not committed.
