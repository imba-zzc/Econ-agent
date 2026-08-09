from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any

from ..provider_router import recommend_data_strategy


@dataclass(frozen=True)
class ResearchPlan:
    case_id: str
    topic: str
    required_series: list[str]
    required_tools: list[str]
    required_caveats: list[str]
    memo_slug: str
    task_type: str | None = None
    suggested_methods: list[str] = field(default_factory=list)
    planner_notes: list[str] = field(default_factory=list)
    data_strategy: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


BASE_PLAN_CONFIGS: dict[str, dict[str, Any]] = {
    "inflation_disinflation_2022": {
        "topic": "inflation",
        "required_series": [
            "CPIAUCSL",
            "CPILFESL",
            "CUSR0000SAH1",
            "CUSR0000SACL1E",
            "UNRATE",
            "CES0500000003",
            "MICH",
            "GSCPI",
        ],
        "required_tools": [
            "get_series",
            "compute_yoy",
            "nkpc_pressure_decomposition",
            "estimate_nkpc_parameters",
            "make_line_chart",
        ],
        "required_caveats": ["shelter lag", "correlation is not causality"],
        "memo_slug": "us_disinflation_2022",
        "task_type": "inflation_price_dynamics",
        "suggested_methods": [
            "inflation component decomposition",
            "new_keynesian_phillips_curve",
            "estimated_nkpc_parameters",
            "inflation expectations and supply-shock proxies",
        ],
    },
    "fomc_inflation_language": {
        "topic": "monetary_policy",
        "required_series": ["DGS2"],
        "required_tools": [
            "search_fed_communications",
            "compare_policy_language",
            "hawkish_dovish_index",
            "communication_market_expectations_gap",
        ],
        "required_caveats": ["committee language", "individual speakers"],
        "memo_slug": "fomc_inflation_language",
        "task_type": "central_bank_communication",
        "suggested_methods": [
            "dictionary text scoring",
            "macro_text_embeddings",
            "communication_market_expectations_gap",
        ],
    },
    "payroll_revisions_2023": {
        "topic": "data_revisions",
        "required_series": ["PAYEMS"],
        "required_tools": ["get_vintage_series", "make_line_chart"],
        "required_caveats": ["vintage data", "latest data"],
        "memo_slug": "payroll_revisions_2023",
        "task_type": "real_time_data_revisions",
        "suggested_methods": ["vintage-data audit", "real-time forecast evaluation"],
    },
    "recession_risk_dashboard": {
        "topic": "recession_risk",
        "required_series": ["UNRATE", "T10Y2Y", "INDPRO", "HOUST", "NFCI"],
        "required_tools": [
            "sahm_rule_indicator",
            "composite_activity_score",
            "financial_conditions_leading_signal",
            "make_line_chart",
        ],
        "required_caveats": ["indicator is not a forecast", "pandemic distortions"],
        "memo_slug": "recession_risk_dashboard",
        "task_type": "business_cycle_recession_risk",
        "suggested_methods": [
            "sahm_rule",
            "yield-curve diagnostics",
            "financial_conditions_leading_signal",
            "dynamic_factor_nowcast",
        ],
    },
    "gdp_nowcast_activity": {
        "topic": "growth_nowcasting",
        "required_series": ["GDPC1", "A261RX1Q020SBEA", "INDPRO", "RSAFS", "HOUST", "UNRATE"],
        "required_tools": ["composite_activity_score", "gdp_gdi_discrepancy", "make_line_chart"],
        "required_caveats": [
            "nowcast is not an official forecast",
            "indicator weights are simplified",
        ],
        "memo_slug": "gdp_nowcast_activity",
        "task_type": "growth_nowcasting",
        "suggested_methods": [
            "dynamic_factor_nowcast",
            "gdpnow_style_nowcast",
            "mixed_frequency_midas",
            "gdp_gdi_statistical_discrepancy",
        ],
    },
    "monetary_policy_rule_gap": {
        "topic": "monetary_policy_rule",
        "required_series": ["FEDFUNDS", "CPILFESL", "T10YIE", "UNRATE", "HLWREALRT"],
        "required_tools": [
            "policy_gap",
            "forward_looking_policy_gap",
            "time_varying_neutral_rate_policy_gap",
            "make_line_chart",
        ],
        "required_caveats": ["rule is a diagnostic", "neutral rate uncertainty"],
        "memo_slug": "monetary_policy_rule_gap",
        "task_type": "monetary_policy_reaction_rule",
        "suggested_methods": [
            "taylor_rule",
            "time_varying_neutral_rate_rule",
            "interest-rate smoothing",
            "forward-looking inflation expectations",
            "policy-rate sensitivity analysis",
        ],
    },
    "monetary_policy_transmission_lp": {
        "topic": "monetary_policy_transmission",
        "required_series": ["FEDFUNDS", "MPHFISURP", "GDPC1", "UNRATE", "BAA10Y", "TOTLL"],
        "required_tools": [
            "local_projection_design",
            "local_projection_iv_irf",
            "structural_nk_dsge_solver",
            "tvp_svar_stochastic_volatility_diagnostic",
            "run_stationarity_test",
            "run_ols",
            "transmission_channel_diagnostics",
            "make_line_chart",
        ],
        "required_caveats": ["shock identification", "small sample"],
        "memo_slug": "monetary_policy_transmission_lp",
        "task_type": "monetary_policy_transmission",
        "suggested_methods": [
            "local_projections",
            "high_frequency_identification",
            "proxy_svar",
            "structural_nk_dsge_solver",
            "tvp_svar_stochastic_volatility",
            "rank_hank_channel_diagnostic",
        ],
    },
}


ADDITIONAL_TASK_TYPES: list[dict[str, Any]] = [
    {
        "task_type": "labor_market_slack_wages",
        "route_case": "recession_risk_dashboard",
        "keywords": [
            "labor market",
            "labour market",
            "wage",
            "wages",
            "slack",
            "vacancy",
            "vacancies",
            "beveridge",
            "jolts",
            "participation",
            "prime-age",
        ],
        "suggested_methods": [
            "wage Phillips-curve diagnostics",
            "Beveridge-curve analysis",
            "labor-market tightness indicators",
        ],
        "planner_notes": [
            "Routed to the recession-risk executable workflow because it already handles labor-market and activity indicators.",
            "A production labor workflow should add JOLTS, participation, quits, and wage-growth decompositions.",
        ],
    },
    {
        "task_type": "fiscal_policy_debt_sustainability",
        "route_case": "gdp_nowcast_activity",
        "keywords": [
            "fiscal",
            "government spending",
            "deficit",
            "public debt",
            "debt sustainability",
            "primary balance",
            "fiscal multiplier",
            "tax cut",
            "stimulus",
        ],
        "suggested_methods": [
            "fiscal impulse accounting",
            "debt sustainability analysis",
            "local projections for fiscal multipliers",
            "synthetic_control_macro_policy",
        ],
        "planner_notes": [
            "Routed to the growth-nowcasting executable workflow as the closest available macro-activity scaffold.",
            "Causal fiscal multipliers require policy timing, instruments, narrative shocks, or quasi-experimental variation.",
        ],
    },
    {
        "task_type": "external_sector_exchange_rates",
        "route_case": "gdp_nowcast_activity",
        "keywords": [
            "exchange rate",
            "dollar",
            "currency",
            "current account",
            "trade balance",
            "net exports",
            "terms of trade",
        ],
        "suggested_methods": [
            "open-economy accounting",
            "external-balance decomposition",
            "exchange-rate pass-through diagnostics",
        ],
        "planner_notes": [
            "Routed to the growth-nowcasting executable workflow because external-sector shocks usually enter growth and inflation through activity components.",
            "Exchange-rate and capital-flow interpretation should state endogeneity and global-risk caveats.",
        ],
    },
    {
        "task_type": "financial_conditions_credit_cycle",
        "route_case": "recession_risk_dashboard",
        "keywords": [
            "financial conditions",
            "credit spread",
            "credit spreads",
            "credit cycle",
            "bank lending",
            "loan growth",
            "risk premium",
            "term premium",
            "corporate spread",
        ],
        "suggested_methods": [
            "financial conditions index",
            "credit-spread recession diagnostics",
            "local projections with financial shocks",
        ],
        "planner_notes": [
            "Routed to the recession-risk executable workflow because credit and financial conditions are common leading-cycle indicators.",
            "Asset prices embed expectations, risk premia, and policy reaction; causal interpretation requires a shock design.",
        ],
    },
    {
        "task_type": "housing_cycle",
        "route_case": "gdp_nowcast_activity",
        "keywords": [
            "housing",
            "mortgage",
            "home price",
            "house prices",
            "housing starts",
            "construction",
            "residential investment",
        ],
        "suggested_methods": [
            "housing-cycle dashboard",
            "rate-sensitive expenditure channel",
            "housing starts and residential investment bridge",
        ],
        "planner_notes": [
            "Routed to the growth-nowcasting executable workflow because HOUST is already part of the activity indicator set.",
            "Housing analysis should separate prices, quantities, mortgage rates, rents, and construction supply constraints.",
        ],
    },
    {
        "task_type": "productivity_potential_output",
        "route_case": "gdp_nowcast_activity",
        "keywords": [
            "productivity",
            "labor productivity",
            "labour productivity",
            "potential output",
            "output gap",
            "tfp",
            "total factor productivity",
            "capacity",
        ],
        "suggested_methods": [
            "growth accounting",
            "production-function potential output",
            "output-gap filtering with real-time caveats",
        ],
        "planner_notes": [
            "Routed to the growth-nowcasting executable workflow because potential-output analysis starts from real activity and labor inputs.",
            "Output-gap estimates are model-dependent and highly revised in real time.",
        ],
    },
    {
        "task_type": "inequality_distributional_macro",
        "route_case": "monetary_policy_transmission_lp",
        "keywords": [
            "inequality",
            "distributional",
            "household balance sheet",
            "balance sheets",
            "wealth distribution",
            "mpc",
            "marginal propensity",
            "heterogeneous household",
        ],
        "suggested_methods": [
            "distributional_national_accounts",
            "hank_transmission",
            "sequence_space_jacobian",
        ],
        "planner_notes": [
            "Routed to the monetary-transmission executable workflow because distributional macro often studies policy transmission channels.",
            "A production version would require microdata, household heterogeneity, or a HANK/sequence-space model.",
        ],
    },
    {
        "task_type": "commodity_energy_supply_shocks",
        "route_case": "inflation_disinflation_2022",
        "keywords": [
            "oil shock",
            "oil price",
            "energy price",
            "commodity",
            "commodities",
            "supply shock",
            "supply chain",
            "food price",
        ],
        "suggested_methods": [
            "inflation component decomposition",
            "supply-shock pass-through",
            "new_keynesian_phillips_curve",
        ],
        "planner_notes": [
            "Routed to the inflation executable workflow because commodity shocks are usually first assessed through price components.",
            "Supply-shock pass-through should separate relative-price movements from persistent inflation.",
        ],
    },
    {
        "task_type": "climate_macro_financial_risk",
        "route_case": "gdp_nowcast_activity",
        "keywords": [
            "climate",
            "carbon",
            "transition risk",
            "physical risk",
            "ngfs",
            "green transition",
            "climate scenario",
        ],
        "suggested_methods": [
            "climate_macro_scenarios",
            "scenario analysis",
            "sector exposure mapping",
        ],
        "planner_notes": [
            "Routed to the growth-nowcasting executable workflow as a macro-activity scaffold.",
            "Climate macro-financial work should be framed as scenario analysis unless a separate identification design is supplied.",
        ],
    },
    {
        "task_type": "global_spillovers_open_economy",
        "route_case": "gdp_nowcast_activity",
        "keywords": [
            "spillover",
            "spillovers",
            "global",
            "china",
            "euro area",
            "emerging market",
            "cross-border",
            "capital flow",
        ],
        "suggested_methods": [
            "open-economy VAR",
            "global factor model",
            "external-sector decomposition",
        ],
        "planner_notes": [
            "Routed to the growth-nowcasting executable workflow because spillovers first enter the current project through activity indicators.",
            "Global spillover analysis should document country coverage, synchronization, exchange-rate regime, and external-demand channels.",
        ],
    },
]


def _make_plan(case_id: str, **overrides: Any) -> ResearchPlan:
    config = dict(BASE_PLAN_CONFIGS[case_id])
    config.update(overrides)
    return ResearchPlan(case_id=case_id, **config)


def _match_keywords(text: str, keywords: list[str]) -> bool:
    return any(keyword in text for keyword in keywords)


def _match_additional_task(text: str) -> dict[str, Any] | None:
    for task in ADDITIONAL_TASK_TYPES:
        if _match_keywords(text, task["keywords"]):
            return task
    return None


def _overlay_task(base_plan: ResearchPlan, task: dict[str, Any]) -> ResearchPlan:
    required_caveats = list(base_plan.required_caveats)
    for note in task.get("planner_notes", []):
        if "causal" in note.lower() and "identification" not in required_caveats:
            required_caveats.append("identification")
    return ResearchPlan(
        case_id=base_plan.case_id,
        topic=base_plan.topic,
        required_series=list(base_plan.required_series),
        required_tools=list(base_plan.required_tools),
        required_caveats=required_caveats,
        memo_slug=base_plan.memo_slug,
        task_type=task["task_type"],
        suggested_methods=list(task["suggested_methods"]),
        planner_notes=list(task["planner_notes"]),
    )


def _plan_research_case(question: str, requested_case: str | None = None) -> ResearchPlan:
    if requested_case in BASE_PLAN_CONFIGS:
        return _make_plan(requested_case)

    text = question.lower()
    if requested_case:
        text = f"{requested_case} {text}"

    additional_task = _match_additional_task(text)
    if additional_task is not None:
        base_plan = _make_plan(additional_task["route_case"])
        return _overlay_task(base_plan, additional_task)

    if (
        "local projection" in text
        or "jorda" in text
        or "impulse response" in text
        or "monetary transmission" in text
        or "policy shock" in text
        or "tightening shock" in text
        or "rate shock" in text
        or "external instrument" in text
        or "lp-iv" in text
        or "2sls" in text
        or "high-frequency" in text
        or "high frequency" in text
        or "dsge" in text
        or "new keynesian" in text
        or "blanchard-kahn" in text
        or "klein" in text
        or "tvp-svar" in text
        or "stochastic volatility" in text
    ):
        return _make_plan("monetary_policy_transmission_lp")

    if (
        "fomc" in text
        or "policy language" in text
        or "inflation language" in text
        or "fed communication" in text
        or "fed communications" in text
        or "hawkish" in text
    ):
        return _make_plan("fomc_inflation_language")

    if "revision" in text or "vintage" in text or "payroll" in text:
        return _make_plan("payroll_revisions_2023")

    if "recession" in text or "sahm" in text or "downturn" in text or "yield curve" in text:
        return _make_plan("recession_risk_dashboard")

    if "nowcast" in text or "gdp" in text or "activity" in text or "growth" in text:
        return _make_plan("gdp_nowcast_activity")

    if "taylor" in text or "policy rule" in text or "policy gap" in text or "fed funds" in text:
        return _make_plan("monetary_policy_rule_gap")

    return _make_plan("inflation_disinflation_2022")


def plan_research(question: str, requested_case: str | None = None) -> ResearchPlan:
    """Select the research workflow and attach an explainable provider strategy."""

    plan = _plan_research_case(question, requested_case=requested_case)
    return replace(plan, data_strategy=recommend_data_strategy(question, topic=plan.topic))
