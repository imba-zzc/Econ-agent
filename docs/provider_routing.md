# Economic Data Provider Routing

Macro AI Lab exposes one explainable routing layer across FRED, ALFRED, BLS,
World Bank, IMF, OECD, and Eurostat. The router separates provider selection
from provider-specific query contracts: it ranks compatible sources, records
why one was selected, and then calls the native adapter.

## Routing Inputs

`route_economic_data` accepts the research question plus structured constraints:

- `indicator`: provider-native indicator or series identifier
- `countries`: provider-native country or geography codes
- `start`, `end`, and `frequency`
- `vintage_date`
- `dataset`, `key`, and `filters` for SDMX or JSON-stat datasets
- `requested_provider` when the caller needs an exact source

The response includes the selected provider, selection reasons, a ranked
candidate list, credential readiness, missing requirements, and the constraints
used in the decision. Set `require_executable` when planning must reject missing
credentials or query fields immediately. `query_economic_data` always applies
the executable constraint, uses the same decision, and
returns normalized observations plus a complete attempt log.

## Selection Policy

| Constraint or topic | Preferred source | Reason |
| --- | --- | --- |
| Point-in-time vintage or revisions | ALFRED | The router treats vintage support as a hard constraint. |
| U.S. labor and prices | BLS | Source-agency authority for labor-market and CPI series. |
| Broad global development comparison | World Bank | Wide country coverage and public Indicators API. |
| WEO, fiscal, debt, or international macro | IMF | Native DataMapper indicators and projections. |
| Harmonized OECD-member statistics | OECD | Native SDMX dataflows. |
| EU, euro-area, or member-state statistics | Eurostat | Official European JSON-stat datasets. |
| General U.S. macro series | FRED | Broad aggregation and higher-frequency coverage. |

The router does not silently translate identifiers across providers. A FRED
series ID, IMF indicator, World Bank indicator, OECD SDMX key, and Eurostat
dataset/filter combination are different contracts. Cross-provider fallback is
therefore attempted only when `fallbacks` contains an explicit mapping.

## Examples

Plan a query without downloading data:

```json
{
  "question": "Compare poverty across Brazil and India",
  "indicator": "SI.POV.DDAY",
  "countries": ["BRA", "IND"]
}
```

Execute an IMF query with an explicitly equivalent World Bank fallback:

```json
{
  "provider": "imf",
  "indicator": "NGDP_RPCH",
  "countries": ["USA"],
  "fallbacks": [
    {
      "provider": "world_bank",
      "indicator": "NY.GDP.MKTP.KD.ZG"
    }
  ]
}
```

Query Eurostat directly:

```json
{
  "dataset": "tec00115",
  "filters": {"geo": ["DE", "FR"], "freq": "A"},
  "start": "2020",
  "end": "2024"
}
```

Provider calls are bounded to 10 MB responses and 5,000 normalized
observations by default. Narrow broad OECD and Eurostat queries with native
keys or filters.

## Official API References

- [World Bank Indicators API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures)
- [IMF DataMapper API](https://www.imf.org/external/datamapper/api/)
- [OECD Data Explorer API](https://www.oecd.org/en/data/insights/data-explainers/2024/09/api.html)
- [Eurostat Statistics API](https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-introduction)
