"""
Driver-based financial forecast simulation.

Re-implements the kind of driver-based budgeting workflow built in Oracle
EPM Cloud, using Python so the model is portable and inspectable.

Forecasts FY 2026 revenue and operating income across three scenarios
(base / upside / downside) by combining customer-acquisition, retention,
and pricing drivers.

Outputs:
  - reports/forecast_scenarios.csv  : quarterly P&L under each scenario
  - reports/driver_assumptions.csv  : the underlying drivers per scenario
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)

# Starting state at end of FY 2025
STARTING_CUSTOMERS = 4_200
STARTING_ARPU = 38_500          # annualized revenue per customer
STARTING_OPEX = 102_000_000     # full-year baseline

# Driver assumptions per scenario
SCENARIOS = {
    "Downside": {
        "new_customers_per_q": 180, "churn_rate_q": 0.045,
        "arpu_growth_q": 0.005, "opex_growth_q": 0.025,
    },
    "Base": {
        "new_customers_per_q": 280, "churn_rate_q": 0.032,
        "arpu_growth_q": 0.015, "opex_growth_q": 0.018,
    },
    "Upside": {
        "new_customers_per_q": 360, "churn_rate_q": 0.024,
        "arpu_growth_q": 0.025, "opex_growth_q": 0.012,
    },
}


def run_scenario(name: str, drivers: dict) -> list[dict]:
    customers = STARTING_CUSTOMERS
    arpu = STARTING_ARPU
    opex_run_rate = STARTING_OPEX / 4

    rows = []
    for q_num, quarter in enumerate(["Q1 2026", "Q2 2026", "Q3 2026", "Q4 2026"], 1):
        # Update customer base
        new = drivers["new_customers_per_q"]
        churned = int(customers * drivers["churn_rate_q"])
        customers = customers + new - churned

        # Update ARPU
        arpu = arpu * (1 + drivers["arpu_growth_q"])

        # Compute revenue (ARPU is annualized -> quarterly = /4)
        revenue = customers * arpu / 4

        # Update opex
        opex_run_rate = opex_run_rate * (1 + drivers["opex_growth_q"])

        operating_income = revenue - opex_run_rate
        op_margin = operating_income / revenue

        rows.append({
            "scenario":         name,
            "quarter":          quarter,
            "customers":        customers,
            "new_customers":    new,
            "churned":          churned,
            "arpu":             round(arpu, 0),
            "revenue":          round(revenue / 1_000_000, 2),
            "opex":             round(opex_run_rate / 1_000_000, 2),
            "operating_income": round(operating_income / 1_000_000, 2),
            "op_margin_pct":    round(op_margin * 100, 1),
        })
    return rows


def main() -> None:
    all_rows = []
    for name, drivers in SCENARIOS.items():
        all_rows.extend(run_scenario(name, drivers))

    with open(REPORTS / "forecast_scenarios.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=all_rows[0].keys())
        w.writeheader()
        w.writerows(all_rows)
    print(f"wrote forecast_scenarios.csv ({len(all_rows)} rows)")

    # Driver assumptions summary
    driver_rows = []
    for name, drivers in SCENARIOS.items():
        driver_rows.append({
            "scenario": name,
            "new_customers_per_q": drivers["new_customers_per_q"],
            "churn_rate_q_pct": round(drivers["churn_rate_q"] * 100, 1),
            "arpu_growth_q_pct": round(drivers["arpu_growth_q"] * 100, 1),
            "opex_growth_q_pct": round(drivers["opex_growth_q"] * 100, 1),
        })
    with open(REPORTS / "driver_assumptions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=driver_rows[0].keys())
        w.writeheader()
        w.writerows(driver_rows)
    print(f"wrote driver_assumptions.csv ({len(driver_rows)} rows)")

    # Print FY 2026 totals per scenario
    print("\nFY 2026 totals:")
    for name in SCENARIOS:
        s_rows = [r for r in all_rows if r["scenario"] == name]
        rev_total = sum(r["revenue"] for r in s_rows)
        oi_total = sum(r["operating_income"] for r in s_rows)
        print(f"  {name:9} revenue ${rev_total:6.1f}M  op income ${oi_total:5.1f}M  "
              f"margin {oi_total/rev_total*100:.1f}%")


if __name__ == "__main__":
    main()
