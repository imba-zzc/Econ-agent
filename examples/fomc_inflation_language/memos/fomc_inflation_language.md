# FOMC Inflation Language After 2021

## Executive Summary
This memo tracks how official FOMC inflation language changed after 2021 using a
small policy-document sample. The workflow counts selected terms related to
inflation, labor-market conditions, and risks, then computes a hawkish/dovish
communication index that can be exported as a policy-language shock series.

## Bottom Line
FOMC inflation language shifted from transitory framing toward persistent
elevated-inflation risk language after 2021. The default index is a deterministic
lexical stance measure; the MCP tool can optionally use Sentence-BERT style
embeddings when the `text-embeddings` extra is installed.

## Research Question and Scope
Research brief supplied to the workflow:

> How did Fed inflation language change after 2021?

## Data Used
Download date: 2026-06-11. Policy documents:

- FOMC statement, June 2021: https://www.federalreserve.gov/newsevents/pressreleases/monetary20210616a.htm
- FOMC statement, June 2022: https://www.federalreserve.gov/newsevents/pressreleases/monetary20220615a.htm
- FOMC statement, June 2023: https://www.federalreserve.gov/newsevents/pressreleases/monetary20230614a.htm
- FOMC statement, June 2024: https://www.federalreserve.gov/newsevents/pressreleases/monetary20240612a.htm

Transformations applied:

- Counted selected terms: inflation, elevated, labor, unemployment, risks.
- Computed a hawkish/dovish index from hawkish and dovish policy-language terms.
- Compared counts across official FOMC statement samples.
- Aligned the communication index with DGS2 changes as a transparent market
  expectation proxy around statement dates.

Market-data input:

- DGS2: Market Yield on U.S. Treasury Securities at 2-Year Constant Maturity; Percent; Daily; Not Seasonally Adjusted; source=offline_sample

## Language Score
Selected-term counts by document:

- 2021-06-16: total selected-term count = 1; counts={'inflation': 1, 'elevated': 0, 'labor': 0, 'unemployment': 0, 'risks': 0}
- 2022-06-15: total selected-term count = 2; counts={'inflation': 1, 'elevated': 1, 'labor': 0, 'unemployment': 0, 'risks': 0}
- 2023-06-14: total selected-term count = 5; counts={'inflation': 2, 'elevated': 1, 'labor': 1, 'unemployment': 0, 'risks': 1}
- 2024-06-12: total selected-term count = 3; counts={'inflation': 1, 'elevated': 1, 'labor': 0, 'unemployment': 1, 'risks': 0}

Hawkish/dovish stance index:

- 2021-06-16: hawkish-dovish index = 0.000; method=lexical_terms; hawkish=1; dovish=1
- 2022-06-15: hawkish-dovish index = 1.000; method=lexical_terms; hawkish=2; dovish=0
- 2023-06-14: hawkish-dovish index = 1.000; method=lexical_terms; hawkish=3; dovish=0
- 2024-06-12: hawkish-dovish index = 0.333; method=lexical_terms; hawkish=2; dovish=1

FinBERT-style sentence probabilities:

- 2021-06-16: FinBERT-style probabilities hawkish=0.500, dovish=0.500, neutral=0.000; method=lexical_fallback
- 2022-06-15: FinBERT-style probabilities hawkish=1.000, dovish=0.000, neutral=0.000; method=lexical_fallback
- 2023-06-14: FinBERT-style probabilities hawkish=1.000, dovish=0.000, neutral=0.000; method=lexical_fallback
- 2024-06-12: FinBERT-style probabilities hawkish=0.500, dovish=0.500, neutral=0.000; method=lexical_fallback

Adjacent-meeting textual surprise:

- 2021-06-16: textual surprise=0.000; cosine similarity to previous=n/a
- 2022-06-15: textual surprise=0.500; cosine similarity to previous=0.500
- 2023-06-14: textual surprise=0.051; cosine similarity to previous=0.949
- 2024-06-12: textual surprise=0.225; cosine similarity to previous=0.775

Communication-market expectation gap:

- 2022-06-15: communication index=1.000; DGS2=3.20; DGS2 change=3.04; communication-minus-market z=-0.530
- 2023-06-14: communication index=1.000; DGS2=4.70; DGS2 change=1.50; communication-minus-market z=0.732
- 2024-06-12: communication index=0.333; DGS2=4.75; DGS2 change=0.05; communication-minus-market z=-0.202

Latest communication-minus-market gap: -0.202 on 2024-06-12 (correlation=0.8572067529331718).

## Research Design
The workflow uses official FOMC statement text rather than market commentary.
This keeps the object of analysis tied to committee communication. The term
count is intentionally transparent: it can flag language shifts, but it should
not be interpreted as a complete hawkish/dovish classifier. The upgraded stance
tool produces a document-level index and a `shock_series` that can be aligned
with macro outcomes in local projections. A production version can switch on
Sentence-BERT or FinBERT-style embeddings, topic models, and human-coded
validation labels.

The workflow now also compares the language shock with a market-implied
expectations proxy. DGS2 is not a pure fed funds futures surprise, but it is a
simple, observable two-year policy-rate expectation proxy. The comparison helps
separate communication that appears to move market expectations from language
that mostly follows market pricing already embedded before the statement.

## Method / Model Used
- Dictionary text score: count selected inflation, labor-market, and risk terms in
  each official policy document.
- Hawkish/dovish stance index: compute a signed communication index from
  hawkish versus dovish policy-language anchors. Positive values are more
  hawkish; negative values are more dovish.
- Optional embedding extension: `hawkish_dovish_index(..., use_embeddings=True)`
  attempts Sentence-BERT style semantic similarity if the optional text
  embedding dependencies and model weights are available.
- FinBERT-style extension: `finbert_policy_sentiment` attempts Hugging Face
  transformer inference and otherwise records a deterministic lexical fallback.
- Textual surprise: `textual_policy_surprise` computes adjacent-document cosine
  distance so language surprises can be passed as LP-IV instruments.
- Time-series diagnostic: compare document-level scores over time to identify
  changes in official language intensity.
- Communication-market gap: compare the standardized hawkish/dovish language
  shock with changes in a market-implied policy-rate proxy; a positive gap means
  language is more hawkish than the contemporaneous market move would imply,
  while a negative gap suggests market pricing moved more than the text score.
- Model boundary: this workflow is not a structural policy-reaction model, and
  the lexical fallback is still less rich than a validated FinBERT or
  sentence-transformer classifier.
- Extension path: use the `shock_series` output as an externally measured
  communication shock in local projections, subject to identification caveats.

## Method Execution Details
1. Select official FOMC statements rather than media summaries or individual
   speeches.
2. Define the dictionary before reading the results to avoid ex post term
   selection.
3. Count selected inflation, labor-market, and risk terms at the document level.
4. Compute the signed hawkish/dovish stance index and retain the document-level
   `shock_series` representation.
5. Estimate sentence-level hawkish/dovish/neutral probabilities through the
   FinBERT adapter when available, with lexical fallback recorded in the trace.
6. Compute adjacent-statement textual surprise from cosine distance between text
   vectors.
7. Load DGS2 on statement dates and compute meeting-to-meeting changes as a
   compact proxy for shifts in market-implied policy expectations.
8. Standardize the communication shock and DGS2 change, then report their gap
   and correlation. This is a diagnostic of communication versus market-pricing
   alignment, not a high-frequency identification design.
9. Preserve document dates and source URLs so language shifts can be connected
   to the policy calendar.
10. Interpret the score as communication intensity, then validate it against the
   original text rather than relying mechanically on term counts.

## Estimand, Identification, and Diagnostics
- Estimand: document-level inflation-risk language intensity, a signed
  hawkish/dovish communication index, and a communication-market expectations
  gap relative to DGS2 changes.
- Identification: measurement design for communication, not identification of
  the FOMC reaction function.
- Diagnostics: alternative dictionaries, document-length normalization,
  embedding-model comparison, and sentence-level review of scored passages.
- Failure mode: keyword counts can miss negation, context, and changes in
  committee wording conventions.

## Evidence
1. The 2021 sample emphasizes transitory inflation factors.
2. The 2022 and 2023 samples emphasize elevated inflation and inflation risks.
3. The 2024 sample keeps inflation elevated language while adding labor-market
   context.
4. The shift in wording is consistent with a move from a supply-normalization
   frame toward a risk-management frame.
5. The DGS2 comparison makes expectation management explicit: if language shifts
   without a comparable market-pricing move, the report flags possible
   communication surprise; if DGS2 moves first, the report treats the statement
   as partly validating market expectations.

## Charts
- `examples\fomc_inflation_language\charts\fomc_language_score.svg`: term-count policy language score and hawkish/dovish index.

## Interpretation
The shift is consistent with the Committee moving from a relative-price and
supply-normalization frame toward a risk-management frame. Committee language
should be separated from individual speakers' views.

## Robustness Checks
- Compare statements with minutes, which provide richer but lagged discussion.
- Separate Chair press-conference language from committee-approved statements.
- Add phrase-level tracking for terms such as "greater confidence", "risks",
  "firming", and "restrictive".
- Validate term-count signals against market-implied policy expectations.
- Replace DGS2 meeting-to-meeting changes with narrow-window fed funds futures,
  OIS, or Eurodollar/SOFR futures surprises for causal communication studies.

## Caveats
- Committee language is consensus language and may hide disagreement.
- Individual speakers can differ from the FOMC statement.
- A lexical hawkish/dovish score is not a complete semantic stance model.
- The communication index can be used as a local-projection shock only after
  timing, exogeneity, and information-effect concerns are addressed.
- Use official Federal Reserve documents for production retrieval.

## Next Steps
1. Build a small FOMC document index covering statements, minutes, SEP materials,
   and press conferences.
2. Add citations at the sentence level.
3. Install the `text-embeddings` extra and compare lexical scores with
   Sentence-BERT or FinBERT-style embedding scores.
4. Compare language shocks with changes in the fed funds target range, market
   pricing, and high-frequency policy surprises.

## Sources
- Federal Reserve Board official FOMC statement URLs listed above.
- Research question: How did Fed inflation language change after 2021?
