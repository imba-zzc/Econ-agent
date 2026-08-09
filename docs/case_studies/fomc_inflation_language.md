# Case Study: FOMC Inflation Language and Market Expectations

## Research Brief

Assess how FOMC inflation language changed after 2021 and whether official
communication moved market expectations or mostly followed market pricing.

## Agent Decision

- Workflow: central-bank communication
- Topic: monetary policy
- Required series: `DGS2`
- Required tools: `search_fed_communications`, `compare_policy_language`,
  `hawkish_dovish_index`, `finbert_policy_sentiment`,
  `textual_policy_surprise`, `communication_market_expectations_gap`
- Required caveats: committee language, individual speakers

## Method

The workflow scores official FOMC statement language with a transparent
dictionary, a hawkish/dovish communication index, and a FinBERT-style semantic
fallback. It can also compute adjacent-meeting textual surprise so communication
novelty can be treated as a dated policy-text shock. It then aligns the dated
communication shock with changes in `DGS2`, using the two-year Treasury yield as
a broad market-implied policy-expectation proxy.

The communication-market gap is descriptive. It helps distinguish language that
looks more hawkish than the market move from statements that appear to validate
market pricing. A causal communication-effect study would require narrow-window
fed funds futures, OIS, or SOFR surprises around the announcement.

## Outputs

- Report: [`examples/fomc_inflation_language/memos/fomc_inflation_language.md`](../../examples/fomc_inflation_language/memos/fomc_inflation_language.md)
- Chart: [`examples/fomc_inflation_language/charts/fomc_language_score.svg`](../../examples/fomc_inflation_language/charts/fomc_language_score.svg)
- Data manifest: [`examples/fomc_inflation_language/artifacts/data_manifest.json`](../../examples/fomc_inflation_language/artifacts/data_manifest.json)
- Tool trace: [`examples/fomc_inflation_language/artifacts/tool_trace.json`](../../examples/fomc_inflation_language/artifacts/tool_trace.json)

## What This Demonstrates

- The agent can treat central-bank text as dated data.
- The report separates language measurement from the reaction function.
- Market expectations are explicitly compared rather than left implicit.
- The caveats distinguish DGS2 diagnostics from high-frequency identification.

## Extensions

- Replace DGS2 with narrow-window fed funds futures, OIS, or SOFR surprises.
- Add FOMC minutes, SEP materials, and press conferences.
- Compare lexical scores with local Sentence-BERT/FinBERT models or cloud API
  embeddings when local hardware is limited.
- Validate scores against human-coded hawkish/dovish labels.
