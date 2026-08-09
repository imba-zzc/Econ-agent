from __future__ import annotations

import os
from typing import Any

from .bls import BlsDataError, bls_get_series
from .data_sources import EconDataError, fred_get_series, fred_get_vintage_series
from .global_data import (
    eurostat_get_series,
    imf_get_series,
    oecd_get_series,
    world_bank_get_series,
)


_EUROPE_TERMS = {
    "eurostat",
    "euro area",
    "eurozone",
    "european union",
    "eu27",
    "europe",
    "germany",
    "france",
    "italy",
    "spain",
    "欧元区",
    "欧盟",
    "欧洲",
    "德国",
    "法国",
    "意大利",
    "西班牙",
}
_DEVELOPMENT_TERMS = {
    "world bank",
    "poverty",
    "development",
    "population",
    "low income",
    "middle income",
    "emerging market",
    "cross-country",
    "世界银行",
    "贫困",
    "发展",
    "人口",
    "新兴市场",
    "跨国",
}
_IMF_TERMS = {
    "imf",
    "world economic outlook",
    "weo",
    "fiscal balance",
    "public debt",
    "current account",
    "balance of payments",
    "forecast",
    "国际货币基金组织",
    "世界经济展望",
    "财政余额",
    "公共债务",
    "经常账户",
    "国际收支",
    "预测",
}
_OECD_TERMS = {
    "oecd",
    "advanced economies",
    "productivity",
    "tax",
    "education",
    "pisa",
    "经合组织",
    "生产率",
    "税收",
    "教育",
}
_US_TERMS = {
    "united states",
    "u.s.",
    " us ",
    "american",
    "federal reserve",
    "fomc",
    "美国",
    "美联储",
    "联邦公开市场委员会",
}
_LABOR_TERMS = {
    "bls",
    "labor",
    "labour",
    "employment",
    "unemployment",
    "wage",
    "payroll",
    "cpi",
    "劳动力",
    "就业",
    "失业",
    "工资",
    "非农",
    "居民消费价格",
}


def _contains(text: str, terms: set[str]) -> bool:
    padded = f" {text.lower()} "
    return any(term in padded for term in terms)


def _candidate(
    provider: str,
    score: int,
    reasons: list[str],
    missing: list[str],
    credential_ready: bool = True,
) -> dict[str, Any]:
    executable = not missing and credential_ready
    return {
        "provider": provider,
        "score": score,
        "reasons": reasons,
        "missing_requirements": missing,
        "credential_ready": credential_ready,
        "executable": executable,
    }


def route_data_request(
    *,
    question: str = "",
    indicator: str | None = None,
    countries: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    frequency: str | None = None,
    vintage_date: str | None = None,
    dataset: str | None = None,
    key: str | None = None,
    filters: dict[str, Any] | None = None,
    requested_provider: str | None = None,
    topic: str | None = None,
    require_executable: bool = True,
) -> dict[str, Any]:
    """Rank official providers using hard capabilities and explainable semantic scores."""

    text = " ".join(
        part for part in [question, topic or "", indicator or "", dataset or ""] if part
    )
    country_codes = {country.upper() for country in countries or []}
    us_focus = _contains(text, _US_TERMS) or country_codes in ({"US"}, {"USA"})
    europe_focus = _contains(text, _EUROPE_TERMS) or bool(
        country_codes & {"DE", "DEU", "FR", "FRA", "IT", "ITA", "ES", "ESP", "EU27_2020"}
    )
    multi_country = len(country_codes) > 1 or _contains(
        text, {"global", "cross-country", "compare"}
    )
    requested = requested_provider.lower().replace("-", "_") if requested_provider else None
    supported = {"fred", "alfred", "bls", "world_bank", "imf", "oecd", "eurostat"}
    if requested and requested not in supported:
        raise ValueError(
            f"Unsupported provider {requested_provider!r}; expected one of {sorted(supported)}"
        )
    candidates = []

    fred_reasons = ["authoritative U.S. macro aggregator"]
    fred_score = 85 if us_focus else 35
    if frequency and frequency.lower() in {"daily", "monthly", "quarterly", "d", "m", "q"}:
        fred_score += 10
        fred_reasons.append("supports requested higher frequency")
    candidates.append(
        _candidate(
            "fred",
            fred_score,
            fred_reasons,
            [] if indicator else ["indicator"],
            credential_ready=bool(os.environ.get("FRED_API_KEY")),
        )
    )

    alfred_reasons = ["point-in-time vintage support"]
    alfred_score = 220 if vintage_date else 20
    candidates.append(
        _candidate(
            "alfred",
            alfred_score,
            alfred_reasons,
            [
                name
                for name, value in (
                    ("indicator", indicator),
                    ("vintage_date", vintage_date),
                )
                if not value
            ],
            credential_ready=bool(os.environ.get("FRED_API_KEY")),
        )
    )

    bls_score = 105 if us_focus and _contains(text, _LABOR_TERMS) else 30
    candidates.append(
        _candidate(
            "bls",
            bls_score,
            ["authoritative U.S. labor and price source"],
            [
                name
                for name, present in (
                    ("indicator", bool(indicator)),
                    ("start_or_end", bool(start or end)),
                )
                if not present
            ],
        )
    )

    world_bank_score = 55
    world_bank_reasons = ["broad no-key international indicators"]
    if multi_country:
        world_bank_score += 25
        world_bank_reasons.append("cross-country request")
    if _contains(text, _DEVELOPMENT_TERMS):
        world_bank_score += 55
        world_bank_reasons.append("development indicator authority")
    candidates.append(
        _candidate(
            "world_bank",
            world_bank_score,
            world_bank_reasons,
            [] if indicator else ["indicator"],
        )
    )

    imf_score = 50
    imf_reasons = ["international macro and WEO projections"]
    if _contains(text, _IMF_TERMS):
        imf_score += 70
        imf_reasons.append("IMF/WEO subject match")
    if multi_country:
        imf_score += 15
    candidates.append(_candidate("imf", imf_score, imf_reasons, [] if indicator else ["indicator"]))

    oecd_score = 45
    oecd_reasons = ["harmonized OECD SDMX statistics"]
    if _contains(text, _OECD_TERMS):
        oecd_score += 70
        oecd_reasons.append("OECD subject/geography match")
    candidates.append(_candidate("oecd", oecd_score, oecd_reasons, [] if dataset else ["dataset"]))

    eurostat_score = 45
    eurostat_reasons = ["official harmonized European statistics"]
    if europe_focus:
        eurostat_score += 85
        eurostat_reasons.append("European geography match")
    candidates.append(
        _candidate("eurostat", eurostat_score, eurostat_reasons, [] if dataset else ["dataset"])
    )

    if vintage_date:
        for candidate in candidates:
            if candidate["provider"] != "alfred":
                candidate["score"] -= 200
                candidate["reasons"].append(
                    "rejected for vintage request: provider has latest data only"
                )
                candidate["executable"] = False
                candidate["missing_requirements"].append("vintage_not_supported")
    if requested:
        for candidate in candidates:
            if candidate["provider"] == requested:
                candidate["score"] += 1_000
                candidate["reasons"].append("explicitly requested provider")
    candidates.sort(key=lambda item: (-item["score"], item["provider"]))
    eligible = [candidate for candidate in candidates if candidate["executable"]]
    requested_candidate = next(
        (candidate for candidate in candidates if candidate["provider"] == requested), None
    )
    if requested_candidate and require_executable and not requested_candidate["executable"]:
        raise ValueError(
            f"Requested provider {requested!r} is not executable: "
            f"{requested_candidate['missing_requirements']}"
        )
    if require_executable and not eligible:
        requirements = {
            candidate["provider"]: candidate["missing_requirements"]
            for candidate in candidates
        }
        raise ValueError(f"No provider can execute this request: {requirements}")
    selected = eligible[0] if require_executable else candidates[0]
    if requested and selected["provider"] != requested:
        if requested_candidate and require_executable:
            raise ValueError(
                f"Requested provider {requested!r} is not executable: "
                f"{requested_candidate['missing_requirements']}"
            )
    return {
        "selected_provider": selected["provider"],
        "selected_score": selected["score"],
        "selection_reasons": selected["reasons"],
        "selected_executable": selected["executable"],
        "selected_missing_requirements": selected["missing_requirements"],
        "candidates": candidates,
        "constraints": {
            "countries": countries or [],
            "frequency": frequency,
            "vintage_date": vintage_date,
            "dataset": dataset,
            "start": start,
            "end": end,
            "filters_present": bool(filters),
            "oecd_key_present": bool(key),
        },
    }


def recommend_data_strategy(question: str, topic: str | None = None) -> dict[str, Any]:
    vintage_date = (
        "unspecified_vintage"
        if _contains(
            question,
            {"vintage", "real-time", "revision", "修订", "数据版本", "当时所知"},
        )
        else None
    )
    frequency = next(
        (
            label
            for label, terms in (
                ("daily", {"daily", "day-by-day", "日度", "每日"}),
                ("monthly", {"monthly", "month-over-month", "月度", "环比"}),
                ("quarterly", {"quarterly", "quarter-over-quarter", "季度"}),
                ("annual", {"annual", "yearly", "year-over-year", "年度", "同比"}),
            )
            if _contains(question, terms)
        ),
        None,
    )
    routing = route_data_request(
        question=question,
        topic=topic,
        frequency=frequency,
        vintage_date=vintage_date,
        require_executable=False,
    )
    return {
        "primary_source": routing["selected_provider"],
        "selection_reasons": routing["selection_reasons"],
        "ranked_sources": [
            {
                "provider": candidate["provider"],
                "score": candidate["score"],
                "reasons": candidate["reasons"],
            }
            for candidate in routing["candidates"][:4]
        ],
        "vintage_required": vintage_date is not None,
        "inferred_constraints": {
            "frequency": frequency,
            "vintage_date": vintage_date,
        },
        "policy": (
            "Use provider-specific identifiers; cross-provider fallback requires an explicit mapping."
        ),
    }


def _execute_provider(provider: str, request: dict[str, Any]) -> dict[str, Any]:
    indicator = request.get("indicator")
    countries = request.get("countries")
    start = request.get("start")
    end = request.get("end")
    if provider == "fred":
        return fred_get_series(
            series_id=indicator,
            observation_start=start,
            observation_end=end,
            frequency=request.get("frequency"),
        )
    if provider == "alfred":
        return fred_get_vintage_series(
            series_id=indicator,
            vintage_date=request.get("vintage_date"),
            observation_start=start,
            observation_end=end,
        )
    if provider == "bls":
        first = int((start or end)[:4])
        last = int((end or start)[:4])
        payload = bls_get_series([indicator], first, last)
        return {"source": "BLS", "provider": "bls", "indicator": {"id": indicator}, **payload}
    if provider == "world_bank":
        return world_bank_get_series(
            indicator=indicator,
            countries=countries,
            start=start,
            end=end,
            frequency=request.get("frequency"),
        )
    if provider == "imf":
        return imf_get_series(indicator=indicator, countries=countries, start=start, end=end)
    if provider == "oecd":
        return oecd_get_series(
            dataset=request.get("dataset"),
            key=request.get("key") or ".",
            start=start,
            end=end,
        )
    if provider == "eurostat":
        return eurostat_get_series(
            dataset=request.get("dataset"),
            filters=request.get("filters"),
            start=start,
            end=end,
        )
    raise ValueError(f"Unsupported provider: {provider}")


def query_economic_data(
    *,
    question: str = "",
    indicator: str | None = None,
    countries: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    frequency: str | None = None,
    vintage_date: str | None = None,
    dataset: str | None = None,
    key: str | None = None,
    filters: dict[str, Any] | None = None,
    provider: str | None = None,
    fallbacks: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Route and execute one query, using only explicitly mapped cross-provider fallbacks."""

    base_request = {
        "question": question,
        "indicator": indicator,
        "countries": countries,
        "start": start,
        "end": end,
        "frequency": frequency,
        "vintage_date": vintage_date,
        "dataset": dataset,
        "key": key,
        "filters": filters,
    }
    routing = route_data_request(**base_request, requested_provider=provider)
    attempts = []
    requests_to_try = [
        {**base_request, "provider": routing["selected_provider"]},
        *[{**base_request, **fallback} for fallback in (fallbacks or [])],
    ]
    for position, request in enumerate(requests_to_try):
        selected_provider = str(request.pop("provider", "")).lower().replace("-", "_")
        try:
            if not selected_provider:
                raise ValueError("Each fallback must specify a provider.")
            result = _execute_provider(selected_provider, request)
            attempts.append(
                {"provider": selected_provider, "status": "ok", "position": position}
            )
            return {
                "ok": True,
                "routing": routing,
                "attempts": attempts,
                "result": result,
            }
        except (BlsDataError, EconDataError, ValueError, TypeError, KeyError) as exc:
            attempts.append(
                {
                    "provider": selected_provider,
                    "status": "failed",
                    "position": position,
                    "reason": str(exc),
                }
            )
    return {
        "ok": False,
        "routing": routing,
        "attempts": attempts,
        "error": "All explicitly mapped provider attempts failed.",
    }
