# Run Macro AI Lab in Five Minutes

This guide is the shortest path from clone to a generated macro research
artifact.

## 1. Create an Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## 2. Run a Research Case

The offline sample mode does not require API keys:

```powershell
python app\run_macro_agent.py --case-id monetary_policy_transmission_lp --output-dir outputs
```

Expected outputs:

```text
outputs/
  memos/monetary_policy_transmission_lp.md
  charts/monetary_policy_transmission_lp.svg
  artifacts/data_manifest.json
  artifacts/tool_trace.json
```

## 3. Open the Static Demo

Open:

```text
demo/index.html
```

Select **Monetary Policy Transmission Local Projection**. The strongest demo
path is:

1. Agent Decision
2. Memo
3. Charts
4. Methods
5. Evals

## 4. Run Validation

```powershell
python -m unittest discover -s tests
python evals\run_eval.py
python evals\run_method_selection_eval.py
python evals\run_planner_eval.py
python evals\generate_eval_report.py
```

The generated report is:

```text
docs/eval_report.md
```

## 5. Optional Live Data

Live FRED/ALFRED and BEA requests require free API credentials. Configure them
as environment variables:

```powershell
$env:FRED_API_KEY = "your_fred_key"
$env:BEA_API_KEY = "your_bea_user_id"
$env:BLS_API_KEY = "your_bls_registration_key"
```

Then run:

```powershell
python app\run_macro_agent.py --live --case-id inflation_disinflation_2022 --output-dir outputs
```

`BLS_API_KEY` is optional; unregistered BLS access works for smaller requests.
