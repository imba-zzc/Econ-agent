from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

FRED_BASE_URL = "https://api.stlouisfed.org/fred"


class EconDataError(RuntimeError):
    """Raised when an economic data provider cannot satisfy a request."""


def _fred_api_key(api_key: str | None = None) -> str:
    key = api_key or os.environ.get("FRED_API_KEY")
    if not key:
        raise EconDataError(
            "FRED_API_KEY is required for live FRED or ALFRED requests. "
            "Set it in the environment or pass api_key explicitly."
        )
    return key


def _fred_get(endpoint: str, params: dict[str, Any], api_key: str | None = None) -> dict[str, Any]:
    query = {key: value for key, value in params.items() if value is not None}
    query["api_key"] = _fred_api_key(api_key)
    query["file_type"] = "json"

    url = f"{FRED_BASE_URL}/{endpoint.lstrip('/')}?{urllib.parse.urlencode(query)}"
    request = urllib.request.Request(url, headers={"User-Agent": "macro-ai-lab/0.1"})

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise EconDataError(f"FRED HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise EconDataError(f"FRED request failed: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise EconDataError("FRED returned a non-JSON response.") from exc


def _coerce_value(value: Any) -> float | None:
    if value in (None, "", ".", "NaN"):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def normalize_observations(raw_observations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    observations: list[dict[str, Any]] = []
    for row in raw_observations:
        observations.append(
            {
                "date": row.get("date"),
                "value": _coerce_value(row.get("value")),
                "realtime_start": row.get("realtime_start"),
                "realtime_end": row.get("realtime_end"),
            }
        )
    return observations


def fred_search_series(
    query: str,
    limit: int = 10,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Search FRED series metadata."""
    payload = _fred_get(
        "series/search",
        {
            "search_text": query,
            "limit": max(1, min(limit, 50)),
            "order_by": "search_rank",
            "sort_order": "asc",
        },
        api_key=api_key,
    )
    series = []
    for item in payload.get("seriess", []):
        series.append(
            {
                "id": item.get("id"),
                "title": item.get("title"),
                "frequency": item.get("frequency"),
                "units": item.get("units"),
                "seasonal_adjustment": item.get("seasonal_adjustment"),
                "observation_start": item.get("observation_start"),
                "observation_end": item.get("observation_end"),
                "last_updated": item.get("last_updated"),
                "popularity": item.get("popularity"),
                "notes": item.get("notes"),
            }
        )
    return {"query": query, "series": series}


def fred_get_series_metadata(series_id: str, api_key: str | None = None) -> dict[str, Any]:
    """Fetch metadata for a single FRED series."""
    payload = _fred_get("series", {"series_id": series_id}, api_key=api_key)
    items = payload.get("seriess", [])
    if not items:
        raise EconDataError(f"No FRED series found for {series_id!r}.")
    return {"series": items[0]}


def fred_get_series(
    series_id: str,
    observation_start: str | None = None,
    observation_end: str | None = None,
    units: str | None = None,
    frequency: str | None = None,
    aggregation_method: str | None = None,
    realtime_start: str | None = None,
    realtime_end: str | None = None,
    limit: int | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Fetch observations for a FRED or ALFRED time series."""
    payload = _fred_get(
        "series/observations",
        {
            "series_id": series_id,
            "observation_start": observation_start,
            "observation_end": observation_end,
            "units": units,
            "frequency": frequency,
            "aggregation_method": aggregation_method,
            "realtime_start": realtime_start,
            "realtime_end": realtime_end,
            "limit": limit,
        },
        api_key=api_key,
    )
    return {
        "source": "FRED",
        "series_id": series_id,
        "parameters": {
            "observation_start": observation_start,
            "observation_end": observation_end,
            "units": units,
            "frequency": frequency,
            "aggregation_method": aggregation_method,
            "realtime_start": realtime_start,
            "realtime_end": realtime_end,
        },
        "observations": normalize_observations(payload.get("observations", [])),
    }


def fred_get_vintage_series(
    series_id: str,
    vintage_date: str,
    observation_start: str | None = None,
    observation_end: str | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Fetch observations as known on a particular vintage date."""
    return fred_get_series(
        series_id=series_id,
        observation_start=observation_start,
        observation_end=observation_end,
        realtime_start=vintage_date,
        realtime_end=vintage_date,
        api_key=api_key,
    )


def core_us_series_catalog() -> dict[str, list[dict[str, str]]]:
    """A small hand-curated catalog for common U.S. macro questions."""
    return {
        "inflation": [
            {"id": "CPIAUCSL", "label": "CPI, all urban consumers"},
            {"id": "CPILFESL", "label": "Core CPI"},
            {"id": "PCEPI", "label": "PCE price index"},
            {"id": "PCEPILFE", "label": "Core PCE price index"},
            {"id": "CUSR0000SAH1", "label": "CPI shelter"},
            {"id": "CUSR0000SACL1E", "label": "CPI commodities less food and energy"},
            {"id": "MICH", "label": "University of Michigan inflation expectations"},
            {"id": "T10YIE", "label": "10-year breakeven inflation rate"},
            {"id": "T5YIFR", "label": "5-year, 5-year forward inflation expectation rate"},
            {"id": "GSCPI", "label": "Global Supply Chain Pressure Index"},
        ],
        "labor_market": [
            {"id": "UNRATE", "label": "Unemployment rate"},
            {"id": "PAYEMS", "label": "Total nonfarm payrolls"},
            {"id": "CIVPART", "label": "Labor force participation rate"},
            {"id": "JTSJOL", "label": "Job openings"},
            {"id": "CES0500000003", "label": "Average hourly earnings, private"},
        ],
        "activity": [
            {"id": "GDP", "label": "Nominal GDP"},
            {"id": "GDPC1", "label": "Real GDP"},
            {"id": "A261RX1Q020SBEA", "label": "Real Gross Domestic Income"},
            {"id": "INDPRO", "label": "Industrial production"},
            {"id": "RSAFS", "label": "Advance retail sales"},
            {"id": "HOUST", "label": "Housing starts"},
        ],
        "financial_conditions": [
            {"id": "FEDFUNDS", "label": "Effective federal funds rate"},
            {"id": "DGS2", "label": "2-year Treasury yield"},
            {"id": "DGS10", "label": "10-year Treasury yield"},
            {"id": "T10Y2Y", "label": "10-year minus 2-year Treasury spread"},
            {"id": "HLWREALRT", "label": "Holston-Laubach-Williams real-time r-star estimate"},
            {"id": "NFCI", "label": "Chicago Fed National Financial Conditions Index"},
            {"id": "ANFCI", "label": "Chicago Fed Adjusted National Financial Conditions Index"},
            {"id": "BAA10Y", "label": "Moody's Baa corporate bond spread over 10-year Treasury"},
            {"id": "TOTLL", "label": "Loans and leases in bank credit"},
            {"id": "MORTGAGE30US", "label": "30-year fixed mortgage rate"},
        ],
    }
