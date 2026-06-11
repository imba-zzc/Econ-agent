# Payroll Revisions and the 2023 Labor-Market Narrative

## Executive Summary
This memo evaluates whether payroll revisions could alter the interpretation of
the 2023 labor-market narrative. The workflow compares latest PAYEMS data with
two vintage snapshots. The purpose is not merely to plot revisions; it is to
show why real-time macro analysis must preserve what was known at the time.

## Bottom Line
Payroll revisions can change the perceived speed of labor-market cooling. In
this case, vintage data and latest data should be compared before drawing
conclusions about whether 2023 payroll growth was resilient or slowing.

## Research Question and Scope
Research brief supplied to the workflow:

> Did payroll revisions change the 2023 labor-market narrative?

## Data Used
Download date: 2026-06-11.

- PAYEMS_latest: All Employees, Total Nonfarm; Thousands of Persons; Monthly; Seasonally Adjusted; source=offline_sample
- PAYEMS_vintage_2023-07-01: All Employees, Total Nonfarm; Thousands of Persons; Monthly; Seasonally Adjusted; source=offline_sample_vintage:2023-07-01
- PAYEMS_vintage_2024-04-01: All Employees, Total Nonfarm; Thousands of Persons; Monthly; Seasonally Adjusted; source=offline_sample_vintage:2024-04-01

Transformations applied:

- Direct comparison of latest PAYEMS with two vintage snapshots.
- Focus on levels because the research question concerns data revisions.

## Revision Readings
Endpoint comparisons in this run:

- Latest versus early vintage: PAYEMS latest endpoint is 158106.0; PAYEMS endpoint is 156214.0; difference is 1892.0.
- Latest versus later vintage: PAYEMS latest endpoint is 158106.0; PAYEMS endpoint is 158106.0; difference is 0.0.

## Research Design
The workflow compares the level path of PAYEMS across vintages. This is the
right design for a revisions question because the object of interest is the data
available to forecasters and policymakers at the time, not only the ultimately
revised historical path. A production version should also compare monthly
changes and three-month average payroll growth across vintages.

## Method / Model Used
- Vintage-data design: compare latest PAYEMS with ALFRED-style vintages to
  preserve the information set available at specific decision dates.
- Revision diagnostic: compare endpoint levels, path differences, and later
  extensions such as monthly changes and three-month average payroll growth.
- Real-time inference: treat payroll revisions as a measurement problem that can
  change the labor-market narrative after the fact.
- Model boundary: this is not a labor-demand model; it is a real-time data
  reliability and narrative-sensitivity diagnostic.

## Method Execution Details
1. Retrieve latest PAYEMS and two ALFRED-style vintages with explicit vintage
   dates.
2. Align the latest and vintage observations on common monthly dates before
   comparing paths.
3. Compare endpoint levels and path differences to distinguish level revisions
   from changes in the implied cooling narrative.
4. Interpret revisions as an information-set problem: what a forecaster could
   know at a given date versus what later revised data show.
5. Preserve vintage dates in the manifest so the research claim can be audited.

## Estimand, Identification, and Diagnostics
- Estimand: revision-induced change in the observed PAYEMS path, not a structural
  labor-demand parameter.
- Identification: real-time measurement comparison. No causal labor-market shock
  is identified.
- Diagnostics: endpoint gaps, path gaps, and whether the sign or magnitude of
  monthly payroll growth changes across vintages.
- Failure mode: if vintage windows have unequal endpoints, restrict to a common
  sample before interpreting revisions.

## Evidence
1. The early 2023 vintage and later vintage do not tell exactly the same story.
2. Latest data can smooth or revise the path that policymakers and forecasters
   saw in real time.
3. The comparison motivates keeping `realtime_start` and `realtime_end` in the
   tool trace for revision-sensitive questions.
4. The artifact manifest explicitly records vintage dates, which makes it
   possible to audit whether a memo used real-time or latest-available data.

## Charts
- `examples\payroll_revisions_2023\charts\payroll_revisions.svg`: latest and vintage PAYEMS paths.

## Interpretation
The key macro lesson is procedural: a real-time labor-market assessment should
not be backtested only on latest data. Vintage data are required when the claim
is about what was known at a particular date.

## Robustness Checks
- Compare PAYEMS revisions with unemployment, labor-force participation, and
  aggregate hours.
- Compute three-month average payroll gains by vintage to avoid overreacting to
  one monthly release.
- Check whether benchmark revisions or monthly revisions drive the difference.
- Evaluate whether revisions change the sign, magnitude, or only the timing of
  the labor-market cooling narrative.

## Caveats
- Vintage data and latest data can differ because of benchmark revisions and
  monthly revisions.
- This sample uses compact offline observations unless live ALFRED retrieval is
  enabled with `FRED_API_KEY`.
- Payroll data are establishment-survey estimates and should be compared with
  other labor-market indicators.

## Next Steps
1. Add a vintage-by-vintage table of three-month payroll growth.
2. Compare establishment-survey payrolls with household-survey employment.
3. Add an event-study view around major payroll revision releases.

## Sources
- FRED/ALFRED-compatible series ID: PAYEMS.
- Research question: Did payroll revisions change the 2023 labor-market narrative?
