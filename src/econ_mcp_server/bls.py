from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

BLS_API_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"


class BlsDataError(RuntimeError):
    """Raised when BLS data cannot be retrieved."""


def _period_to_date(year: str, period: str) -> str:
    if period.startswith("M") and period[1:].isdigit() and period != "M13":
        return f"{year}-{int(period[1:]):02d}-01"
    if period.startswith("Q") and period[1:].isdigit():
        month = (int(period[1:]) - 1) * 3 + 1
        return f"{year}-{month:02d}-01"
    return f"{year}-12-31"


def bls_get_series(
    series_ids: list[str],
    start_year: int,
    end_year: int,
    registration_key: str | None = None,
) -> dict[str, Any]:
    """Fetch one or more BLS time series."""
    body: dict[str, Any] = {
        "seriesid": series_ids,
        "startyear": str(start_year),
        "endyear": str(end_year),
    }
    key = registration_key or os.environ.get("BLS_API_KEY")
    if key:
        body["registrationkey"] = key

    request = urllib.request.Request(
        BLS_API_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "macro-ai-lab/0.1"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body_text = exc.read().decode("utf-8", errors="replace")
        raise BlsDataError(f"BLS HTTP {exc.code}: {body_text}") from exc
    except urllib.error.URLError as exc:
        raise BlsDataError(f"BLS request failed: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise BlsDataError("BLS returned a non-JSON response.") from exc

    if payload.get("status") != "REQUEST_SUCCEEDED":
        messages = "; ".join(payload.get("message", []))
        raise BlsDataError(f"BLS request did not succeed: {messages}")

    series_output = []
    for item in payload.get("Results", {}).get("series", []):
        observations = []
        for row in item.get("data", []):
            observations.append(
                {
                    "date": _period_to_date(row.get("year", ""), row.get("period", "")),
                    "value": float(row["value"]),
                    "year": row.get("year"),
                    "period": row.get("period"),
                    "period_name": row.get("periodName"),
                    "footnotes": row.get("footnotes", []),
                }
            )
        observations.sort(key=lambda row: row["date"])
        series_output.append({"series_id": item.get("seriesID"), "observations": observations})

    return {"source": "BLS", "series": series_output}

