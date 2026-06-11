from __future__ import annotations

import json
from pathlib import Path

from econ_mcp_server.research_registry import list_research_methods

CASES_PATH = Path(__file__).with_name("method_selection_cases.jsonl")

KEYWORD_RULES = [
    (
        {"nowcast", "mixed-frequency", "monthly", "quarterly", "retail", "industrial"},
        ["mixed_frequency_midas", "dynamic_factor_nowcast", "gdpnow_style_nowcast"],
    ),
    (
        {"gdi", "statistical discrepancy", "income-side", "expenditure-side"},
        ["gdp_gdi_statistical_discrepancy", "dynamic_factor_nowcast"],
    ),
    (
        {"taylor rule", "forward-looking", "smoothing", "breakeven", "policy inertia"},
        ["taylor_rule"],
    ),
    (
        {"time-varying", "neutral real rate", "r-star", "hlwrealrt", "restrictive"},
        ["time_varying_neutral_rate_rule", "taylor_rule"],
    ),
    (
        {"high-frequency", "fomc", "surprises", "external instruments", "transmission"},
        ["high_frequency_identification", "local_projection_iv", "proxy_svar", "local_projections"],
    ),
    (
        {"dsge", "new keynesian", "blanchard-kahn", "klein", "saddle path"},
        ["structural_nk_dsge_solver", "dsge_reference", "new_keynesian_phillips_curve"],
    ),
    (
        {"tvp-svar", "stochastic volatility", "regime", "time-varying parameter"},
        ["tvp_svar_stochastic_volatility"],
    ),
    (
        {"treated", "donor pool", "state-level", "fiscal stimulus", "comparable states"},
        ["synthetic_control_macro_policy"],
    ),
    (
        {"households", "balance sheets", "liquid wealth", "mpcs", "income exposure"},
        ["hank_transmission", "sequence_space_jacobian"],
    ),
    (
        {"rank", "hank", "credit spreads", "bank lending", "liquidity-constrained"},
        ["rank_hank_channel_diagnostic", "hank_transmission"],
    ),
    (
        {"communication", "statements", "speeches", "minutes", "embeddings", "topic"},
        ["macro_text_embeddings"],
    ),
    (
        {"hawkish", "market expectations", "two-year", "2-year", "treasury yield", "moves or follows"},
        ["communication_market_expectations_gap", "macro_text_embeddings"],
    ),
    (
        {"inflation persistence", "slack", "expectations", "supply-shock"},
        ["new_keynesian_phillips_curve"],
    ),
    (
        {"nkpc parameters", "beta", "kappa", "theta", "actual inflation", "supply-chain pressure"},
        ["estimated_nkpc_parameters", "new_keynesian_phillips_curve"],
    ),
    (
        {"nfci", "financial conditions index", "leading signal", "transmission lags"},
        ["financial_conditions_leading_signal", "sahm_rule"],
    ),
    (
        {"climate", "transition scenarios", "macro-financial", "sectoral exposure"},
        ["climate_macro_scenarios"],
    ),
]


def select_methods(question: str) -> list[str]:
    text = question.lower()
    selected: list[str] = []
    for keywords, methods in KEYWORD_RULES:
        if any(keyword in text for keyword in keywords):
            for method in methods:
                if method not in selected:
                    selected.append(method)
    return selected


def load_cases() -> list[dict[str, object]]:
    return [
        json.loads(line)
        for line in CASES_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main() -> None:
    registry = list_research_methods()
    cases = load_cases()
    passed = 0
    rows = []
    for case in cases:
        expected = set(case["expected_methods"])
        selected = set(select_methods(str(case["question"])))
        missing = sorted(expected - selected)
        unknown = sorted(method for method in selected if method not in registry)
        ok = not missing and not unknown
        passed += int(ok)
        rows.append(
            {
                "id": case["id"],
                "ok": ok,
                "selected_methods": sorted(selected),
                "missing_expected": missing,
                "unknown_methods": unknown,
            }
        )

    print(json.dumps({"passed": passed, "total": len(cases), "cases": rows}, indent=2))
    if passed != len(cases):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
