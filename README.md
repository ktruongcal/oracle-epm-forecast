# Oracle EPM Cloud: Financial Forecasting Simulation

Driver-based financial forecast and planning workflow originally built in Oracle EPM Cloud, re-implemented here in Python so the model is fully portable, inspectable, and version-controllable.

Forecasts FY 2026 revenue and operating income across three scenarios (downside, base, upside) by combining customer acquisition, churn, ARPU growth, and opex growth as independent driver assumptions.

## What it does

1. **Driver setup** for each scenario (new customers/q, churn rate, ARPU growth, opex growth)
2. **Run forward model** over 4 quarters, updating customer base, ARPU, revenue, and opex each step
3. **Compute scenarios** and produce per-quarter P&L under each
4. **Export** for sensitivity analysis and stakeholder review

## Sample output

```
FY 2026 totals:
  Downside  revenue $162.9M  op income $54.4M  margin 33.4%
  Base      revenue $182.1M  op income $75.4M  margin 41.4%
  Upside    revenue $198.3M  op income $93.2M  margin 47.0%
```

## Why driver-based

Driver-based forecasting separates assumptions (which the FP&A team owns) from mechanics (which the model owns). Stakeholders adjust 4 driver values per scenario; the model recomputes the full P&L. That's the discipline Oracle EPM enforces and what this implementation mirrors.

## Running it

```bash
python src/forecast_model.py
```

## Layout

```
oracle-epm-forecast/
├── src/forecast_model.py
└── reports/
    ├── forecast_scenarios.csv
    └── driver_assumptions.csv
```
