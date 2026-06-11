# Planner Task Taxonomy

The planner now separates two concepts:

- `case_id`: the runnable workflow used by the local runner.
- `task_type`: the macroeconomic task category inferred from the research brief.

This allows Macro AI Lab to recognize more macro research questions than the
seven fully implemented workflows, while still routing each question to the
nearest reproducible scaffold.

## Runnable Workflow Cases

| Case ID | Main task |
| --- | --- |
| `inflation_disinflation_2022` | Inflation decomposition and price dynamics |
| `payroll_revisions_2023` | Real-time data revisions |
| `fomc_inflation_language` | Central-bank communication |
| `recession_risk_dashboard` | Recession risk and cycle diagnostics |
| `gdp_nowcast_activity` | Growth nowcasting and activity assessment |
| `monetary_policy_rule_gap` | Policy-rule diagnostic |
| `monetary_policy_transmission_lp` | Local-projection monetary transmission |

## Additional Task Types

| Task type | Routed case | Typical questions | Suggested methods |
| --- | --- | --- | --- |
| `labor_market_slack_wages` | `recession_risk_dashboard` | Wages, vacancies, Beveridge curve, participation, labor tightness | Wage Phillips curve, Beveridge curve, labor-market tightness indicators |
| `fiscal_policy_debt_sustainability` | `gdp_nowcast_activity` | Fiscal impulse, deficits, public debt, fiscal multipliers | Debt sustainability, fiscal impulse accounting, local projections, synthetic control |
| `external_sector_exchange_rates` | `gdp_nowcast_activity` | Exchange rates, current account, trade balance, capital flows | Open-economy accounting, pass-through diagnostics, external-balance decomposition |
| `financial_conditions_credit_cycle` | `recession_risk_dashboard` | Credit spreads, bank lending, financial conditions, term premia | Financial conditions index, credit-spread diagnostics, local projections |
| `housing_cycle` | `gdp_nowcast_activity` | Mortgage rates, housing starts, home prices, residential investment | Housing-cycle dashboard, rate-sensitive expenditure channel |
| `productivity_potential_output` | `gdp_nowcast_activity` | Productivity, potential output, output gap, TFP | Growth accounting, production-function potential output, real-time output-gap caveats |
| `inequality_distributional_macro` | `monetary_policy_transmission_lp` | Distributional policy effects, household balance sheets, MPCs | Distributional National Accounts, HANK, sequence-space Jacobians |
| `commodity_energy_supply_shocks` | `inflation_disinflation_2022` | Oil, energy, commodities, supply chains, food prices | Inflation decomposition, supply-shock pass-through, NKPC framing |
| `climate_macro_financial_risk` | `gdp_nowcast_activity` | Climate transition risk, physical risk, NGFS scenarios | Scenario analysis, sector exposure mapping, climate macro-financial stress testing |
| `global_spillovers_open_economy` | `gdp_nowcast_activity` | Global spillovers, China, euro area, emerging markets, capital flows | Open-economy VAR, global factor model, external-sector decomposition |

## Why Route To Existing Cases?

The current project intentionally distinguishes recognition from full
implementation. The planner can recognize many common macro tasks, but the local
runner only executes workflows that already have deterministic data, chart, memo,
manifest, and trace logic. The routed case is therefore the closest reproducible
scaffold, not a claim that the full specialized workflow is implemented.

## Validation

Run:

```powershell
python evals\run_planner_eval.py
```

The generated `docs/eval_report.md` also includes the planner task taxonomy
evaluation.
