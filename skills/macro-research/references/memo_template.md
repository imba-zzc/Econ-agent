# Macro Research Report Template

Use this structure for final research reports. The output should read like a
compact professional research note, not a short answer.

When the user provides a long research brief, preserve the requested scope,
sample period, geography, method/model preferences, robustness checks, and
identification constraints. If a requested element cannot be executed with the
available data or tools, state that explicitly under Limitations or Next Steps.

```markdown
# Title

## Executive Summary
One short paragraph with the main answer, confidence level, and the key evidence.

## Bottom Line
One to three sentences with the main answer and confidence level.

## Research Question
Restate the question, scope, geography, date range, and decision context.

## Data and Sample
- Series ID, title, provider, units, frequency, seasonal adjustment
- Download date or vintage date
- Transformations applied
- Sample period and whether the run uses latest, vintage, or offline sample data

## Method / Model Used
- Name the method or model, such as inflation decomposition, vintage-data
  comparison, Sahm-rule-style indicator, nowcast-style composite, bridge model,
  dynamic-factor reference, Taylor-rule-style diagnostic, local projection,
  proxy-SVAR upgrade path, New Keynesian Phillips Curve framing, HANK channel
  reference, or text-scoring model
- State the model inputs, transformations, and output
- Separate descriptive accounting methods from causal, structural, or predictive
  models

## Method Execution Details
- For each method, list the required inputs and exact series or documents used
- Explain the transformation steps, such as percentage changes, z-scores,
  moving averages, vintage alignment, text counts, or policy-rule calculations
- Explain how the output should be interpreted, including signs, magnitudes,
  thresholds, scores, gaps, and uncertainty
- State which robustness checks would validate or challenge the method

## Assumptions and Identification
State identifying assumptions, model boundaries, omitted variables, and whether
the result is descriptive, correlational, predictive, or causal.

## Estimand, Identification, and Diagnostics
- Define the estimand or diagnostic object, such as a component inflation rate,
  policy-rule gap, local-projection coefficient, nowcast score, recession-risk
  signal, or communication-intensity score
- State what assumptions would be required for causal interpretation
- State whether the current implementation satisfies those assumptions
- Report diagnostics: sample size, aligned dates, controls, model fit, component
  contributions, threshold status, sensitivity grid, or validation design
- Explain failure modes and what evidence would overturn the preferred reading

## Evidence
Numbered claims tied to data, charts, or cited text.

## Model Output and Diagnostics
- Key transformed values, scores, gaps, or revision comparisons
- How to interpret the sign, magnitude, and uncertainty of the output

## Charts
- Chart title and artifact path
- What the chart shows

## Interpretation
Economic interpretation. Separate accounting contribution from causal claims.

## Robustness and Sensitivity
- Alternative data definitions, transformations, model specifications, and
  vintage/latest comparisons

## Limitations
Measurement issues, revisions, frequency mismatches, omitted variables, and
identification limits.

## Next Steps
Concrete extensions that would make the report stronger.

## Sources
Data providers, series IDs, and document citations.
```
