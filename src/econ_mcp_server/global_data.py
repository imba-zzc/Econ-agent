from __future__ import annotations

import csv
import io
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from itertools import product
from typing import Any

from .data_sources import EconDataError


WORLD_BANK_BASE_URL = "https://api.worldbank.org/v2"
IMF_DATAMAPPER_BASE_URL = "https://www.imf.org/external/datamapper/api/v2"
OECD_SDMX_BASE_URL = "https://sdmx.oecd.org/public/rest/v1/data"
EUROSTAT_BASE_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
DEFAULT_MAX_RESPONSE_BYTES = 10 * 1024 * 1024
DEFAULT_MAX_OBSERVATIONS = 5_000
MAX_EUROSTAT_FILTER_COMBINATIONS = 25
_FILTER_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


def _request_bytes(
    url: str,
    *,
    accept: str,
    max_response_bytes: int = DEFAULT_MAX_RESPONSE_BYTES,
) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"Accept": accept, "User-Agent": "macro-ai-lab/0.1 (+economic-research)"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > max_response_bytes:
                raise EconDataError(
                    f"Provider response is {content_length} bytes; narrow the query below "
                    f"{max_response_bytes} bytes."
                )
            payload = response.read(max_response_bytes + 1)
    except urllib.error.HTTPError as exc:
        body = exc.read(500).decode("utf-8", errors="replace")
        raise EconDataError(f"Provider HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise EconDataError(f"Provider request failed: {exc.reason}") from exc
    except (OSError, ValueError) as exc:
        raise EconDataError(f"Provider response could not be read: {exc}") from exc
    if len(payload) > max_response_bytes:
        raise EconDataError(
            f"Provider response exceeded {max_response_bytes} bytes; narrow the query."
        )
    return payload


def _request_json(url: str, *, max_response_bytes: int = DEFAULT_MAX_RESPONSE_BYTES) -> Any:
    payload = _request_bytes(
        url,
        accept="application/json, application/vnd.sdmx.data+json",
        max_response_bytes=max_response_bytes,
    )
    try:
        return json.loads(payload.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EconDataError("Provider returned a non-JSON response.") from exc


def _year(value: str | None) -> str | None:
    if value is None:
        return None
    match = re.match(r"^(\d{4})", value)
    if not match:
        raise ValueError(f"Expected a year or ISO date, got {value!r}.")
    return match.group(1)


def _coerce_number(value: Any) -> float | None:
    if value in (None, "", ":", "..", "NaN"):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def world_bank_get_series(
    indicator: str,
    countries: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    frequency: str | None = None,
    max_observations: int = DEFAULT_MAX_OBSERVATIONS,
) -> dict[str, Any]:
    """Query the World Bank Indicators API V2 and normalize country observations."""

    country_path = ";".join(countries or ["all"])
    params: dict[str, Any] = {"format": "json", "per_page": max_observations}
    start_year, end_year = _year(start), _year(end)
    if start_year or end_year:
        params["date"] = f"{start_year or end_year}:{end_year or start_year}"
    if frequency:
        params["frequency"] = frequency.upper()[0]
    url = (
        f"{WORLD_BANK_BASE_URL}/country/{urllib.parse.quote(country_path, safe=';')}/indicator/"
        f"{urllib.parse.quote(indicator, safe='._-')}?{urllib.parse.urlencode(params)}"
    )
    payload = _request_json(url)
    if not isinstance(payload, list) or len(payload) < 2:
        if isinstance(payload, dict) and payload.get("message"):
            raise EconDataError(f"World Bank error: {payload['message']}")
        raise EconDataError("World Bank returned an unexpected response shape.")
    page_metadata = payload[0] if isinstance(payload[0], dict) else {}
    rows = payload[1] if isinstance(payload[1], list) else []
    observations = []
    indicator_metadata: dict[str, Any] = {"id": indicator}
    for row in rows[:max_observations]:
        if not isinstance(row, dict):
            continue
        row_indicator = row.get("indicator") or {}
        row_country = row.get("country") or {}
        if isinstance(row_indicator, dict):
            indicator_metadata = {
                "id": row_indicator.get("id", indicator),
                "label": row_indicator.get("value"),
            }
        observations.append(
            {
                "date": row.get("date"),
                "value": _coerce_number(row.get("value")),
                "country": row.get("countryiso3code"),
                "country_label": (
                    row_country.get("value") if isinstance(row_country, dict) else None
                ),
                "dimensions": {"country": row.get("countryiso3code")},
            }
        )
    observations.sort(key=lambda item: (str(item.get("country")), str(item.get("date"))))
    return {
        "source": "World Bank",
        "provider": "world_bank",
        "indicator": indicator_metadata,
        "dataset": "World Development Indicators",
        "frequency": frequency or "provider_default",
        "observations": observations,
        "metadata": {
            "page": page_metadata.get("page"),
            "pages": page_metadata.get("pages"),
            "total": page_metadata.get("total"),
            "last_updated": page_metadata.get("lastupdated"),
            "source_url": url,
        },
    }


def imf_get_series(
    indicator: str,
    countries: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    max_observations: int = DEFAULT_MAX_OBSERVATIONS,
) -> dict[str, Any]:
    """Query the IMF DataMapper API and normalize annual country observations."""

    base_url = os.environ.get("IMF_DATAMAPPER_BASE_URL", IMF_DATAMAPPER_BASE_URL).rstrip("/")
    path_parts = [indicator, *(countries or [])]
    path = "/".join(urllib.parse.quote(part, safe="._-") for part in path_parts)
    params: dict[str, Any] = {}
    start_year, end_year = _year(start), _year(end)
    if start_year or end_year:
        first, last = int(start_year or end_year), int(end_year or start_year)
        if first > last:
            raise ValueError("start must not be after end")
        if last - first > 200:
            raise ValueError("IMF period range is limited to 200 years")
        params["periods"] = ",".join(str(year) for year in range(first, last + 1))
    url = f"{base_url}/{path}"
    if params:
        url += f"?{urllib.parse.urlencode(params)}"
    payload = _request_json(url)
    if not isinstance(payload, dict):
        raise EconDataError("IMF returned an unexpected response shape.")
    values = payload.get("values", {}).get(indicator, {})
    if not isinstance(values, dict):
        raise EconDataError(f"IMF response did not contain values for {indicator!r}.")
    observations = []
    for country, periods in values.items():
        if not isinstance(periods, dict):
            continue
        for period, value in periods.items():
            observations.append(
                {
                    "date": str(period),
                    "value": _coerce_number(value),
                    "country": country,
                    "dimensions": {"country": country},
                }
            )
            if len(observations) >= max_observations:
                break
        if len(observations) >= max_observations:
            break
    observations.sort(key=lambda item: (str(item.get("country")), str(item.get("date"))))
    api_metadata = payload.get("api", {})
    indicator_metadata = {}
    if isinstance(api_metadata, dict):
        indicators = api_metadata.get("indicators", {})
        if isinstance(indicators, dict):
            indicator_metadata = indicators.get(indicator, {}) or {}
    return {
        "source": "International Monetary Fund",
        "provider": "imf",
        "indicator": {"id": indicator, **indicator_metadata},
        "dataset": (
            indicator_metadata.get("dataset")
            if isinstance(indicator_metadata, dict)
            else None
        ),
        "frequency": "annual",
        "observations": observations,
        "metadata": {"source_url": url, "api_version": "v2"},
    }


def oecd_get_series(
    dataset: str,
    key: str = ".",
    start: str | None = None,
    end: str | None = None,
    max_observations: int = DEFAULT_MAX_OBSERVATIONS,
) -> dict[str, Any]:
    """Query an OECD SDMX dataflow and normalize SDMX-CSV observations."""

    encoded_dataset = urllib.parse.quote(dataset, safe="@,._-")
    encoded_key = urllib.parse.quote(key or ".", safe="+._-")
    params: dict[str, Any] = {"format": "csvfilewithlabels"}
    if start:
        params["startPeriod"] = start
    if end:
        params["endPeriod"] = end
    url = f"{OECD_SDMX_BASE_URL}/{encoded_dataset}/{encoded_key}?{urllib.parse.urlencode(params)}"
    raw = _request_bytes(url, accept="text/csv, application/vnd.sdmx.data+csv")
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    except UnicodeDecodeError as exc:
        raise EconDataError("OECD returned a non-UTF-8 CSV response.") from exc
    observations = []
    excluded = {"OBS_VALUE", "TIME_PERIOD", "OBS_STATUS", "ACTION", "STRUCTURE", "STRUCTURE_ID"}
    for row in reader:
        if not isinstance(row, dict):
            continue
        dimensions = {
            key: value
            for key, value in row.items()
            if key not in excluded and value not in (None, "")
        }
        observations.append(
            {
                "date": row.get("TIME_PERIOD"),
                "value": _coerce_number(row.get("OBS_VALUE")),
                "country": row.get("REF_AREA"),
                "status": row.get("OBS_STATUS"),
                "dimensions": dimensions,
            }
        )
        if len(observations) >= max_observations:
            break
    return {
        "source": "Organisation for Economic Co-operation and Development",
        "provider": "oecd",
        "indicator": {"id": key},
        "dataset": dataset,
        "frequency": "dataset_defined",
        "observations": observations,
        "metadata": {"source_url": url, "format": "SDMX-CSV"},
    }


def _category_codes(dimension: dict[str, Any], expected_size: int) -> list[str]:
    category = dimension.get("category", {}) if isinstance(dimension, dict) else {}
    index = category.get("index", {}) if isinstance(category, dict) else {}
    if isinstance(index, list):
        return [str(value) for value in index]
    if isinstance(index, dict):
        ordered = sorted(index.items(), key=lambda item: int(item[1]))
        return [str(code) for code, _ in ordered]
    return [str(index) for index in range(expected_size)]


def normalize_jsonstat(payload: dict[str, Any], max_observations: int) -> list[dict[str, Any]]:
    dimension_ids = payload.get("id", [])
    sizes = payload.get("size", [])
    dimensions = payload.get("dimension", {})
    if (
        not isinstance(dimension_ids, list)
        or not isinstance(sizes, list)
        or len(dimension_ids) != len(sizes)
    ):
        raise EconDataError("JSON-stat dimensions are malformed.")
    codes_by_dimension = []
    for dimension_id, size in zip(dimension_ids, sizes):
        dimension = dimensions.get(dimension_id, {}) if isinstance(dimensions, dict) else {}
        codes_by_dimension.append(_category_codes(dimension, int(size)))
    values = payload.get("value", {})
    statuses = payload.get("status", {})
    if isinstance(values, list):
        value_items = ((index, value) for index, value in enumerate(values) if value is not None)
    elif isinstance(values, dict):
        value_items = ((int(index), value) for index, value in values.items())
    else:
        raise EconDataError("JSON-stat values are malformed.")
    observations = []
    for flat_index, value in value_items:
        remainder = flat_index
        positions = [0] * len(sizes)
        for index in range(len(sizes) - 1, -1, -1):
            size = int(sizes[index])
            positions[index] = remainder % size
            remainder //= size
        row_dimensions = {
            str(dimension_id): codes_by_dimension[index][positions[index]]
            for index, dimension_id in enumerate(dimension_ids)
        }
        status = None
        if isinstance(statuses, list) and flat_index < len(statuses):
            status = statuses[flat_index]
        elif isinstance(statuses, dict):
            status = statuses.get(str(flat_index))
        observations.append(
            {
                "date": row_dimensions.get("time") or row_dimensions.get("TIME_PERIOD"),
                "value": _coerce_number(value),
                "country": row_dimensions.get("geo") or row_dimensions.get("REF_AREA"),
                "status": status,
                "dimensions": row_dimensions,
            }
        )
        if len(observations) >= max_observations:
            break
    return observations


def eurostat_get_series(
    dataset: str,
    filters: dict[str, Any] | None = None,
    start: str | None = None,
    end: str | None = None,
    max_observations: int = DEFAULT_MAX_OBSERVATIONS,
) -> dict[str, Any]:
    """Query Eurostat Statistics API and normalize JSON-stat 2.0 observations."""

    filter_names = []
    filter_values = []
    for name, raw_value in (filters or {}).items():
        if not _FILTER_NAME.fullmatch(name):
            raise ValueError(f"Invalid Eurostat filter name: {name!r}")
        values = raw_value if isinstance(raw_value, list) else [raw_value]
        if not values:
            raise ValueError(f"Eurostat filter {name!r} must contain at least one value.")
        filter_names.append(name)
        filter_values.append(values)
    combinations = list(product(*filter_values)) if filter_values else [()]
    if len(combinations) > MAX_EUROSTAT_FILTER_COMBINATIONS:
        raise ValueError(
            "Eurostat multi-value filters expand to "
            f"{len(combinations)} requests; limit is {MAX_EUROSTAT_FILTER_COMBINATIONS}."
        )

    encoded_dataset = urllib.parse.quote(dataset, safe="._-")
    observations = []
    source_urls = []
    payloads = []
    for combination in combinations:
        params: list[tuple[str, Any]] = [("format", "JSON"), ("lang", "EN")]
        if start:
            params.append(("sinceTimePeriod", start))
        if end:
            params.append(("untilTimePeriod", end))
        params.extend(zip(filter_names, combination))
        url = f"{EUROSTAT_BASE_URL}/{encoded_dataset}?{urllib.parse.urlencode(params)}"
        payload = _request_json(url)
        if not isinstance(payload, dict):
            raise EconDataError("Eurostat returned an unexpected response shape.")
        source_urls.append(url)
        payloads.append(payload)
        remaining = max_observations - len(observations)
        observations.extend(normalize_jsonstat(payload, max_observations=remaining))
        if len(observations) >= max_observations:
            break
    first_payload = payloads[0]
    observations.sort(
        key=lambda item: (
            str(item.get("country")),
            str(item.get("date")),
            str(item.get("dimensions")),
        )
    )
    return {
        "source": "Eurostat",
        "provider": "eurostat",
        "indicator": {"id": dataset, "label": first_payload.get("label")},
        "dataset": dataset,
        "frequency": "dataset_defined",
        "observations": observations,
        "metadata": {
            "source_url": source_urls[0],
            "source_urls": source_urls,
            "request_count": len(source_urls),
            "updated": first_payload.get("updated"),
            "provider_source": first_payload.get("source"),
            "version": first_payload.get("version"),
        },
    }
