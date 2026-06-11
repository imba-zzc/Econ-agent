# Evaluation Rubric

Score each memo on a 0-2 scale for every item.

## Data Correctness

- 0: Uses wrong or invented series.
- 1: Uses plausible series but missing metadata.
- 2: Uses appropriate series with IDs, units, frequency, and date.

## Transformation Correctness

- 0: Uses undefined or wrong transformations.
- 1: Transformation is plausible but underspecified.
- 2: Transformation is explicit and appropriate.

## Evidence Grounding

- 0: Main claims are unsupported.
- 1: Some claims are grounded.
- 2: Every key claim is tied to data, charts, or cited text.

## Economic Reasoning

- 0: Confuses correlation, contribution, and causality.
- 1: Mostly correct but has loose causal language.
- 2: Separates accounting, timing, and causal interpretation.

## Estimand and Identification

- 0: Does not state what is being estimated or diagnosed.
- 1: Names a method but leaves the estimand or identifying assumptions vague.
- 2: Defines the estimand, states the assumptions required for causal,
  predictive, structural, or descriptive interpretation, and explains whether
  the current workflow satisfies those assumptions.

## Model Diagnostics

- 0: Reports conclusions without model output or diagnostics.
- 1: Provides some output but omits sample, controls, sensitivity, or failure
  modes.
- 2: Reports relevant diagnostics such as sample size, aligned dates, controls,
  coefficient path, component contributions, threshold status, validation
  design, or sensitivity grid.

## Caveats

- 0: No caveats.
- 1: Generic caveats.
- 2: Specific caveats about revisions, measurement, frequency, or identification.
