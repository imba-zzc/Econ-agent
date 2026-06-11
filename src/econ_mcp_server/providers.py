from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from .data_sources import EconDataError, fred_get_series, fred_get_vintage_series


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

    def get_series(
        self,
        series_id: str,
        metadata: dict[str, Any],
        start: str,
        end: str,
    ) -> SeriesResult:
        payload = fred_get_series(
            series_id=series_id,
            observation_start=start,
            observation_end=end,
        )
        return SeriesResult(
            metadata=SeriesMetadata(
                series_id=series_id,
                title=metadata["title"],
                units=metadata["units"],
                frequency=metadata["frequency"],
                seasonal_adjustment=metadata["seasonal_adjustment"],
                provider="FRED",
                source="live",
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
        payload = fred_get_vintage_series(
            series_id=series_id,
            vintage_date=vintage_date,
            observation_start=start,
            observation_end=end,
        )
        return SeriesResult(
            metadata=SeriesMetadata(
                series_id=series_id,
                title=metadata["title"],
                units=metadata["units"],
                frequency=metadata["frequency"],
                seasonal_adjustment=metadata["seasonal_adjustment"],
                provider="ALFRED",
                source=f"live_vintage:{vintage_date}",
            ),
            observations=[
                Observation(date=row["date"], value=row["value"])
                for row in payload["observations"]
            ],
        )


def get_provider(live: bool) -> DataProvider:
    return FredProvider() if live else SampleProvider()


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
        return result, {"tool": "get_series", "series_id": series_id, "provider": provider.name, "status": "ok"}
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
        }
