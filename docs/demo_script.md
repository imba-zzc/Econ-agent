# Demo Script

Use this script to record a 60 to 90 second project demo.

## 1. Open The Static Demo

Open `demo/index.html`.

Narration:

"Macro AI Lab turns detailed macro research briefs into reproducible research
reports. The static demo shows the full workflow: brief, agent decision, tool
trace, report, chart, artifacts, and eval checks."

## 2. Show The Research Brief

Select "U.S. disinflation drivers" and scroll through the research brief.

Narration:

"The input is not just a short question. It specifies scope, sample, method
execution details, robustness checks, and report requirements."

## 3. Show Agent Decision

Point to the Agent Decision panel.

Narration:

"The planner chooses an inflation workflow, identifies the CPI accounting block,
adds the NKPC proxy and estimated beta-kappa-theta layer, lists the core inputs,
and shows the planner path before the report is written."

## 4. Run The Trace

Click "Run Demo".

Narration:

"The trace shows the deterministic MCP-style steps: classify the task, retrieve
series, transform data, create a chart, and save artifacts."

## 5. Show Outputs

Open the Memo, Chart, Artifacts, Evals, and Methods tabs.

Narration:

"The output is a research report with method execution details and caveats, a
chart artifact, a data manifest, a tool trace for reproducibility, and a method
registry that separates implemented methods from scaffolds and references. The
newer cases also show time-varying r-star policy gaps, financial-conditions
leading signals, and communication-market expectation gaps."

## 6. Show The Advanced Case

Select "Monetary transmission LP".

Narration:

"This case demonstrates the more research-oriented side of the project. The
agent defines a local-projection estimand, constructs horizon-specific design
matrices, estimates OLS diagnostics with Newey-West/HAC confidence bands, and
reports ADF stationarity checks plus Durbin-Watson residual diagnostics before
stating why raw policy-rate changes are not enough for causal monetary-policy
transmission. It also adds credit-spread and bank-lending diagnostics so the
memo can discuss RANK versus HANK-style transmission channels without claiming
to solve a full HANK model."

## 7. Show Validation

Open `docs/eval_report.md` or the Evals tab.

Narration:

"The project includes deterministic artifact checks and method-selection evals.
The report checks provenance, method sections, identification discussion,
diagnostics, caveats, and planning behavior."

## 8. Optional Streamlit Demo

Run:

```powershell
streamlit run app\streamlit_app.py
```

Narration:

"The Streamlit app is the interactive runner. It accepts a long research brief,
runs the workflow, displays the agent decision, and provides downloadable
artifacts."
