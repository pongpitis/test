# Replenishment demand-forecasting demo (XGBoost)

Standalone Python demo, separate from the Next.js app in this repo, modeled on
the "Demand Forecasting & Replenishment at 7-Eleven" / "Tanpin Kanri (AITK)"
slides: sales/item/promo/store data feeds a demand forecast, which drives a
replenishment policy, tracked against the two KPIs from the slides — **stock
day** (excess inventory) and **stock out** (unmet demand).

## What it does

1. `generate_sample_data.py` — generates 2 years of synthetic daily sales for
   10 stores x 5 SKUs (~36.5k rows), with weekday/seasonal patterns, holiday
   spikes, and promo weeks.
2. `train_and_evaluate.py`:
   - Builds calendar + lag/rolling-mean features per (store, SKU).
   - Trains an `XGBRegressor` to forecast next-day demand, on a chronological
     train/test split (last 60 days held out).
   - Feeds the forecast into a simple order-up-to-level replenishment policy
     and simulates day-by-day inventory for one store/SKU.
   - Compares that against a naive baseline (7-day moving average forecast)
     on stock-out rate and average excess stock ("stock day").
   - Writes charts and metrics to `output/` (gitignored — regenerate as
     needed).

## Run it

```bash
pip install -r requirements.txt
python3 train_and_evaluate.py
```

Outputs land in `output/`:
- `actual_vs_predicted.png` — forecast vs actual demand, test period
- `feature_importance.png` — what drives the XGBoost forecast
- `kpi_comparison.png` — stock-out rate & excess stock, naive vs XGBoost
- `metrics.json`, `demo_series.csv`, `feature_importance.csv`, `sales_history.csv`

On the default synthetic data this comes out to roughly:
- Forecast error (MAE): **6.35** (XGBoost) vs **9.17** (naive), ~31% lower
- Stock-out rate: **6.7%** (XGBoost) vs **18.3%** (naive) of days in the test
  window, for essentially the same average excess stock

An interactive version of these charts (with a CSV download) is published as
a Claude Artifact — ask in the session that generated this demo for the link
if you don't have it.
