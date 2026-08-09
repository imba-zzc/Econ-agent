from __future__ import annotations

import os
from typing import Any


_SOURCES: tuple[dict[str, Any], ...] = (
    {
        "id": "offline_sample",
        "name": "Bundled offline sample data",
        "coverage": "Deterministic compact series used by all seven example workflows",
        "credential_env": None,
        "credential_required": False,
        "supports_vintages": True,
        "tools": ["run_workflow"],
    },
    {
        "id": "fred",
        "name": "Federal Reserve Economic Data (FRED)",
        "coverage": (
            "U.S. macroeconomic time series, search, metadata, transformations, and caching"
        ),
        "credential_env": "FRED_API_KEY",
        "credential_required": True,
        "supports_vintages": False,
        "tools": ["fred_search_series", "fred_get_metadata", "fred_get_series"],
    },
    {
        "id": "alfred",
        "name": "Archival Federal Reserve Economic Data (ALFRED)",
        "coverage": "Point-in-time vintages and revision-sensitive macroeconomic series",
        "credential_env": "FRED_API_KEY",
        "credential_required": True,
        "supports_vintages": True,
        "tools": ["fred_get_vintage_series"],
    },
    {
        "id": "bls",
        "name": "U.S. Bureau of Labor Statistics",
        "coverage": "Employment, unemployment, CPI, wages, and labor-market series",
        "credential_env": "BLS_API_KEY",
        "credential_required": False,
        "supports_vintages": False,
        "tools": ["bls_get_series"],
    },
    {
        "id": "world_bank",
        "name": "World Bank Indicators API",
        "coverage": "Global development, population, poverty, and cross-country indicators",
        "credential_env": None,
        "credential_required": False,
        "supports_vintages": False,
        "tools": ["world_bank_get_series", "query_economic_data"],
    },
    {
        "id": "imf",
        "name": "IMF DataMapper API",
        "coverage": "International macroeconomic indicators and World Economic Outlook projections",
        "credential_env": None,
        "credential_required": False,
        "supports_vintages": False,
        "tools": ["imf_get_series", "query_economic_data"],
    },
    {
        "id": "oecd",
        "name": "OECD Data Explorer SDMX API",
        "coverage": "Harmonized OECD statistics exposed through SDMX dataflows",
        "credential_env": None,
        "credential_required": False,
        "supports_vintages": False,
        "tools": ["oecd_get_series", "query_economic_data"],
    },
    {
        "id": "eurostat",
        "name": "Eurostat Statistics API",
        "coverage": "Official harmonized European statistics in JSON-stat format",
        "credential_env": None,
        "credential_required": False,
        "supports_vintages": False,
        "tools": ["eurostat_get_series", "query_economic_data"],
    },
    {
        "id": "bea",
        "name": "U.S. Bureau of Economic Analysis",
        "coverage": "NIPA, GDP, personal income, regional, industry, and international accounts",
        "credential_env": "BEA_API_KEY",
        "credential_required": True,
        "supports_vintages": False,
        "tools": ["bea_get_dataset_list", "bea_get_parameter_values", "bea_get_data"],
    },
    {
        "id": "federal_reserve_policy",
        "name": "Federal Reserve policy communications",
        "coverage": "Statements, minutes, speeches, press releases, and policy-language analysis",
        "credential_env": None,
        "credential_required": False,
        "supports_vintages": False,
        "tools": ["search_fed_communications", "retrieve_fed_document", "compare_policy_language"],
    },
)


def data_source_catalog(available_only: bool = False) -> dict[str, Any]:
    """Return capabilities and credential readiness without exposing secret values."""

    sources = []
    for definition in _SOURCES:
        credential_env = definition["credential_env"]
        credential_configured = bool(credential_env and os.environ.get(credential_env))
        available = not definition["credential_required"] or credential_configured
        entry = {
            **definition,
            "credential_configured": credential_configured,
            "available": available,
            "status": "ready" if available else "credential_required",
        }
        if not available_only or available:
            sources.append(entry)
    return {
        "sources": sources,
        "source_count": len(sources),
        "selection_guidance": {
            "current_us_macro": "Prefer FRED; use BLS or BEA when the source agency matters.",
            "revision_sensitive": "Prefer ALFRED vintages and record the vintage date.",
            "global_development": (
                "Prefer World Bank for broad cross-country development indicators."
            ),
            "international_macro": "Prefer IMF for WEO and international macro indicators.",
            "oecd_comparison": "Prefer OECD SDMX for harmonized OECD-member comparisons.",
            "european_statistics": "Prefer Eurostat for official EU and euro-area statistics.",
            "offline_reproducibility": "Use bundled sample data.",
            "policy_language": "Use Federal Reserve policy communications.",
            "fallback_policy": (
                "Do not translate identifiers implicitly; cross-provider fallback requires an "
                "explicit indicator or dataset mapping."
            ),
        },
    }
