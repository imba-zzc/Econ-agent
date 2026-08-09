from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from .data_sources import EconDataError, fred_get_series, fred_get_vintage_series

DEFAULT_CACHE_TTL_SECONDS = 24 * 60 * 60
_LAST_LIVE_REQUEST_AT = 0.0


@dataclass(frozen=True)
class Observation:
    date: str
    value: float | None


@dataclass(frozen=True)
class SeriesMetadata:
    series_id: str
    title: str
    units: str
    frequency: str
    seasonal_adjustment: str
    provider: str
    source: str


@dataclass(frozen=True)
class SeriesResult:
    metadata: SeriesMetadata
    observations: list[Observation]

    def as_observations(self) -> list[dict[str, Any]]:
        return [{"date": row.date, "value": row.value} for row in self.observations]

    def manifest_entry(self) -> dict[str, str]:
        return {
            "title": self.metadata.title,
            "units": self.metadata.units,
            "frequency": self.metadata.frequency,
            "seasonal_adjustment": self.metadata.seasonal_adjustment,
            "provider": self.metadata.provider,
            "source": self.metadata.source,
        }


class DataProvider(Protocol):
    name: str

    def get_series(
        self,
        series_id: str,
        metadata: dict[str, Any],
        start: str,
        end: str,
    ) -> SeriesResult:
        ...

    def get_vintage_series(
        self,
        series_id: str,
        metadata: dict[str, Any],
        vintage_date: str,
        start: str,
        end: str,
    ) -> SeriesResult:
        ...


def _cache_disabled() -> bool:
    values = [
        os.environ.get("ECON_MCP_CACHE_DISABLED", ""),
        os.environ.get("ECON_MCP_DISABLE_CACHE", ""),
    ]
    return any(value.lower() in {"1", "true", "yes"} for value in values)


def _cache_ttl_seconds() -> int:
    raw_value = os.environ.get("ECON_MCP_CACHE_TTL_SECONDS")
    if raw_value is None:
        return DEFAULT_CACHE_TTL_SECONDS
    try:
        return max(0, int(raw_value))
    except ValueError:
        return DEFAULT_CACHE_TTL_SECONDS


def _cache_path() -> Path:
    raw_path = os.environ.get("ECON_MCP_CACHE_FILE")
    if raw_path:
        return Path(raw_path)
    cache_dir = Path(os.environ.get("ECON_MCP_CACHE_DIR", ".cache/econ_mcp_server"))
    return cache_dir / "live_data_cache.json"


def _cache_key(parts: dict[str, Any]) -> str:
    raw = json.dumps(parts, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _read_cache(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}
    return payload if isinstance(payload, dict) else {}


def _write_cache(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    tmp_path.replace(path)


def _cache_get(
    parts: dict[str, Any],
    allow_expired: bool = False,
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    if _cache_disabled():
        return None, {"status": "disabled"}
    path = _cache_path()
    key = _cache_key(parts)
    cache = _read_cache(path)
    entry = cache.get(key)
    if not isinstance(entry, dict):
        return None, {"status": "miss", "key": key}
    created_at = float(entry.get("created_at", 0.0))
    age_seconds = max(0.0, time.time() - created_at)
    ttl_seconds = _cache_ttl_seconds()
    payload = entry.get("payload")
    if isinstance(payload, dict) and (allow_expired or age_seconds <= ttl_seconds):
        return payload, {
            "status": "hit" if age_seconds <= ttl_seconds else "stale_hit",
            "key": key,
            "age_seconds": age_seconds,
            "ttl_seconds": ttl_seconds,
        }
    return None, {"status": "expired", "key": key, "age_seconds": age_seconds, "ttl_seconds": ttl_seconds}


def _cache_set(parts: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    if _cache_disabled():
        return {"status": "disabled"}
    path = _cache_path()
    key = _cache_key(parts)
    cache = _read_cache(path)
    cache[key] = {"created_at": time.time(), "key_parts": parts, "payload": payload}
    _write_cache(path, cache)
    return {"status": "stored", "key": key, "ttl_seconds": _cache_ttl_seconds()}


def _rate_limit_live_request() -> None:
    global _LAST_LIVE_REQUEST_AT
    try:
        min_interval = float(os.environ.get("ECON_MCP_RATE_LIMIT_SECONDS", "0.25"))
    except ValueError:
        min_interval = 0.25
    if min_interval <= 0:
        return
    now = time.monotonic()
    elapsed = now - _LAST_LIVE_REQUEST_AT
    if elapsed < min_interval:
        time.sleep(min_interval - elapsed)
    _LAST_LIVE_REQUEST_AT = time.monotonic()


def observations_from_pairs(rows: list[tuple[str, float]]) -> list[Observation]:
    return [Observation(date=row_date, value=value) for row_date, value in rows]


class SampleProvider:
    name = "sample"

    def get_series(
        self,
        series_id: str,
        metadata: dict[str, Any],
        start: str,
        end: str,
    ) -> SeriesResult:
        return SeriesResult(
            metadata=SeriesMetadata(
                series_id=series_id,
                title=metadata["title"],
                units=metadata["units"],
                frequency=metadata["frequency"],
                seasonal_adjustment=metadata["seasonal_adjustment"],
                provider="sample",
                source="offline_sample",
            ),
            observations=observations_from_pairs(metadata["observations"]),
        )

    def get_vintage_series(
        self,
        series_id: str,
        metadata: dict[str, Any],
        vintage_date: str,
        start: str,
        end: str,
    ) -> SeriesResult:
        vintage_key = f"vintage_{vintage_date}"
        observations = metadata.get(vintage_key, metadata["observations"])
        return SeriesResult(
            metadata=SeriesMetadata(
                series_id=series_id,
                title=metadata["title"],
                units=metadata["units"],
                frequency=metadata["frequency"],
                seasonal_adjustment=metadata["seasonal_adjustment"],
                provider="sample",
                source=f"offline_sample_vintage:{vintage_date}",
            ),
            observations=observations_from_pairs(observations),
        )


class FredProvider:
    name = "FRED"

    def __init__(self) -> None:
        self.last_cache_status: dict[str, Any] = {"status": "not_used"}

    def get_series(
        self,
        series_id: str,
        metadata: dict[str, Any],
        start: str,
        end: str,
    ) -> SeriesResult:
        key_parts = {
            "provider": self.name,
            "kind": "series",
            "series_id": series_id,
            "start": start,
            "end": end,
            "vintage_date": None,
        }
        payload, cache_status = _cache_get(key_parts)
        source = "live_cache"
        if payload is None:
            try:
                _rate_limit_live_request()
                payload = fred_get_series(
                    series_id=series_id,
                    observation_start=start,
                    observation_end=end,
                )
                cache_status = _cache_set(key_parts, payload)
                source = "live"
            except EconDataError:
                stale_payload, stale_status = _cache_get(key_parts, allow_expired=True)
                if stale_payload is None:
                    self.last_cache_status = cache_status
                    raise
                payload = stale_payload
                cache_status = {**stale_status, "status": "stale_fallback"}
                source = "live_cache_stale"
        self.last_cache_status = cache_status
        return SeriesResult(
            metadata=SeriesMetadata(
                series_id=series_id,
                title=metadata["title"],
                units=metadata["units"],
                frequency=metadata["frequency"],
                seasonal_adjustment=metadata["seasonal_adjustment"],
                provider="FRED",
                source=source,
            ),
            observations=[
                Observation(date=row["date"], value=row["value"])
                for row in payload["observations"]
            ],
        )

    def get_vintage_series(
        self,
        series_id: str,
        metadata: dict[str, Any],
        vintage_date: str,
        start: str,
        end: str,
    ) -> SeriesResult:
        key_parts = {
            "provider": self.name,
            "kind": "vintage_series",
            "series_id": series_id,
            "start": start,
            "end": end,
            "vintage_date": vintage_date,
        }
        payload, cache_status = _cache_get(key_parts)
        source = f"live_vintage_cache:{vintage_date}"
        if payload is None:
            try:
                _rate_limit_live_request()
                payload = fred_get_vintage_series(
                    series_id=series_id,
                    vintage_date=vintage_date,
                    observation_start=start,
                    observation_end=end,
                )
                cache_status = _cache_set(key_parts, payload)
                source = f"live_vintage:{vintage_date}"
            except EconDataError:
                stale_payload, stale_status = _cache_get(key_parts, allow_expired=True)
                if stale_payload is None:
                    self.last_cache_status = cache_status
                    raise
                payload = stale_payload
                cache_status = {**stale_status, "status": "stale_fallback"}
                source = f"live_vintage_cache_stale:{vintage_date}"
        self.last_cache_status = cache_status
        return SeriesResult(
            metadata=SeriesMetadata(
                series_id=series_id,
                title=metadata["title"],
                units=metadata["units"],
                frequency=metadata["frequency"],
                seasonal_adjustment=metadata["seasonal_adjustment"],
                provider="ALFRED",
                source=source,
            ),
            observations=[
                Observation(date=row["date"], value=row["value"])
                for row in payload["observations"]
            ],
        )


def get_provider(live: bool) -> DataProvider:
    return FredProvider() if live else SampleProvider()


def _cache_trace(provider: DataProvider) -> dict[str, Any]:
    status = getattr(provider, "last_cache_status", None)
    return {"cache": status} if isinstance(status, dict) else {}


def safe_get_series(
    provider: DataProvider,
    fallback: DataProvider,
    series_id: str,
    metadata: dict[str, Any],
    start: str,
    end: str,
    allow_fallback: bool = True,
) -> tuple[SeriesResult, dict[str, Any]]:
    try:
        result = provider.get_series(series_id, metadata, start, end)
        return result, {
            "tool": "get_series",
            "series_id": series_id,
            "provider": provider.name,
            "status": "ok",
            **_cache_trace(provider),
        }
    except EconDataError as exc:
        if not allow_fallback:
            raise EconDataError(
                f"{provider.name} failed for {series_id}; strict live mode disallows "
                f"offline sample fallback: {exc}"
            ) from exc
        result = fallback.get_series(series_id, metadata, start, end)
        return result, {
            "tool": "get_series",
            "series_id": series_id,
            "provider": provider.name,
            "status": "fallback",
            "fallback_provider": fallback.name,
            "reason": str(exc),
            **_cache_trace(provider),
        }


def safe_get_vintage_series(
    provider: DataProvider,
    fallback: DataProvider,
    series_id: str,
    metadata: dict[str, Any],
    vintage_date: str,
    start: str,
    end: str,
    allow_fallback: bool = True,
) -> tuple[SeriesResult, dict[str, Any]]:
    try:
        result = provider.get_vintage_series(series_id, metadata, vintage_date, start, end)
        return result, {
            "tool": "get_vintage_series",
            "series_id": series_id,
            "provider": provider.name,
            "vintage_date": vintage_date,
            "status": "ok",
            **_cache_trace(provider),
        }
    except EconDataError as exc:
        if not allow_fallback:
            raise EconDataError(
                f"{provider.name} failed for {series_id} vintage {vintage_date}; "
                f"strict live mode disallows offline sample fallback: {exc}"
            ) from exc
        result = fallback.get_vintage_series(series_id, metadata, vintage_date, start, end)
        return result, {
            "tool": "get_vintage_series",
            "series_id": series_id,
            "provider": provider.name,
            "vintage_date": vintage_date,
            "status": "fallback",
            "fallback_provider": fallback.name,
            "reason": str(exc),
            **_cache_trace(provider),
        }
