"""
Generate synthetic convenience-store sales data for the replenishment demo.

Mirrors the setup described in the "Demand Forecasting & Replenishment at
7-Eleven" slide: many (store, SKU) combinations, daily granularity, with
weekday/seasonal patterns, promos, and holidays driving demand. This is
fully synthetic data meant to illustrate the modeling approach, not real
7-Eleven figures.

Run directly to write ml-demo/output/sales_history.csv, or import
`generate_sales_history()` from other scripts in this folder.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

RANDOM_SEED = 42

STORES = [f"STORE_{i:02d}" for i in range(1, 11)]  # 10 stores

# Each SKU has its own base demand level, weekly pattern strength, and
# sensitivity to promotions -- rough stand-ins for real product categories.
SKUS = {
    "BOTTLED_WATER": {"base": 40, "weekend_lift": 0.35, "promo_lift": 0.5, "price": 15},
    "INSTANT_NOODLES": {"base": 25, "weekend_lift": 0.10, "promo_lift": 0.7, "price": 12},
    "RICE_SNACK": {"base": 18, "weekend_lift": 0.20, "promo_lift": 0.6, "price": 20},
    "FRESH_MILK": {"base": 22, "weekend_lift": 0.05, "promo_lift": 0.3, "price": 25},
    "ENERGY_DRINK": {"base": 30, "weekend_lift": 0.15, "promo_lift": 0.8, "price": 30},
}

START_DATE = "2024-01-01"
N_DAYS = 730  # 2 years of daily history

# A handful of fixed public-holiday-style demand spikes (month, day).
HOLIDAYS = {(1, 1), (4, 13), (4, 14), (4, 15), (5, 1), (12, 25), (12, 31)}


def _promo_calendar(rng: np.random.Generator, dates: pd.DatetimeIndex) -> np.ndarray:
    """~1 promo week out of every 6, independently per SKU/store combo."""
    promo = np.zeros(len(dates), dtype=int)
    week = 0
    while week * 7 < len(dates):
        if rng.random() < 1 / 6:
            start = week * 7
            end = min(start + 7, len(dates))
            promo[start:end] = 1
        week += 1
    return promo


def generate_sales_history(seed: int = RANDOM_SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(START_DATE, periods=N_DAYS, freq="D")

    rows = []
    for store in STORES:
        # Each store has its own overall traffic multiplier.
        store_multiplier = rng.uniform(0.7, 1.4)
        # Mild upward trend over the two years (store growing in popularity).
        trend = np.linspace(0, rng.uniform(0.05, 0.2), N_DAYS)

        for sku, cfg in SKUS.items():
            promo = _promo_calendar(rng, dates)
            base = cfg["base"] * store_multiplier
            noise = rng.normal(0, base * 0.15, N_DAYS)

            demand = np.empty(N_DAYS)
            for i, d in enumerate(dates):
                is_weekend = d.dayofweek >= 5
                is_holiday = (d.month, d.day) in HOLIDAYS
                seasonal = 1 + 0.15 * np.sin(2 * np.pi * d.dayofyear / 365.25)

                mean = base * seasonal * (1 + trend[i])
                if is_weekend:
                    mean *= 1 + cfg["weekend_lift"]
                if is_holiday:
                    mean *= 1.6
                if promo[i]:
                    mean *= 1 + cfg["promo_lift"]

                demand[i] = mean

            demand = demand + noise
            demand = rng.poisson(np.clip(demand, 0.1, None)).astype(float)

            df = pd.DataFrame(
                {
                    "date": dates,
                    "store_id": store,
                    "sku_id": sku,
                    "price": cfg["price"],
                    "promo_flag": promo,
                    "units_sold": demand,
                }
            )
            rows.append(df)

    history = pd.concat(rows, ignore_index=True)
    history["day_of_week"] = history["date"].dt.dayofweek
    history["is_weekend"] = (history["day_of_week"] >= 5).astype(int)
    history["month"] = history["date"].dt.month
    history["is_holiday"] = history["date"].apply(
        lambda d: int((d.month, d.day) in HOLIDAYS)
    )
    history = history.sort_values(["store_id", "sku_id", "date"]).reset_index(drop=True)
    return history


if __name__ == "__main__":
    out_path = "ml-demo/output/sales_history.csv"
    df = generate_sales_history()
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df):,} rows -> {out_path}")
    print(df.head())
