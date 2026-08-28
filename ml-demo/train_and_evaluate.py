"""
XGBoost demand-forecasting + replenishment demo, modeled on the "Tanpin
Kanri (AITK)" pipeline slide:

  Data collection (sales fact, item profile, promotion, store profile)
    -> feature extraction
    -> build & train model (XGBoost)
    -> demand forecasting
    -> replenishment model
    -> KPIs: stock days, stock out

Steps:
  1. Load/generate the synthetic sales history (generate_sample_data.py).
  2. Feature-extraction: calendar features + lag/rolling-mean features per
     (store, sku), the same kind of "sales fact" features a real Tanpin
     Kanri pipeline would build.
  3. Train an XGBoost regressor to forecast next-day units_sold.
  4. Feed forecasts into a simple replenishment model (order-up-to-level
     policy) and simulate inventory day by day on a held-out test period.
  5. Compare against a naive baseline (7-day moving average forecast) using
     the two KPIs from the slide: stock day (excess inventory carried) and
     stock out (demand that couldn't be filled).
  6. Save charts to ml-demo/output/.

Run: python3 ml-demo/train_and_evaluate.py
"""

from __future__ import annotations

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from xgboost import XGBRegressor

from generate_sample_data import generate_sales_history

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
TEST_DAYS = 60  # holdout period per store/sku, in days
LEAD_TIME_DAYS = 1  # days between placing a replenishment order and it arriving
SERVICE_COVERAGE_DAYS = 1.4  # order-up-to target: cover this many days of forecast demand
DEMO_STORE = "STORE_03"
DEMO_SKU = "RICE_SNACK"


# ---------------------------------------------------------------------------
# Feature extraction
# ---------------------------------------------------------------------------

def build_features(history: pd.DataFrame) -> pd.DataFrame:
    df = history.copy()
    df = df.sort_values(["store_id", "sku_id", "date"])
    grp = df.groupby(["store_id", "sku_id"], sort=False)["units_sold"]

    df["lag_1"] = grp.shift(1)
    df["lag_7"] = grp.shift(7)

    # Roll per (store, sku) group off of yesterday's demand, not today's.
    df["_shifted"] = grp.shift(1)
    grouped_shifted = df.groupby(["store_id", "sku_id"])["_shifted"]
    df["rolling_mean_7"] = grouped_shifted.transform(lambda s: s.rolling(7).mean())
    df["rolling_mean_28"] = grouped_shifted.transform(lambda s: s.rolling(28).mean())
    df["rolling_std_7"] = grouped_shifted.transform(lambda s: s.rolling(7).std())
    df = df.drop(columns=["_shifted"])

    df["store_id_code"] = df["store_id"].astype("category").cat.codes
    df["sku_id_code"] = df["sku_id"].astype("category").cat.codes

    df = df.dropna().reset_index(drop=True)
    return df


FEATURE_COLS = [
    "store_id_code",
    "sku_id_code",
    "price",
    "promo_flag",
    "day_of_week",
    "is_weekend",
    "is_holiday",
    "month",
    "lag_1",
    "lag_7",
    "rolling_mean_7",
    "rolling_mean_28",
    "rolling_std_7",
]
TARGET_COL = "units_sold"


# ---------------------------------------------------------------------------
# Train / test split (chronological, per store/sku, to avoid leakage)
# ---------------------------------------------------------------------------

def chronological_split(df: pd.DataFrame, test_days: int = TEST_DAYS):
    cutoff = df["date"].max() - pd.Timedelta(days=test_days)
    train = df[df["date"] <= cutoff]
    test = df[df["date"] > cutoff]
    return train, test


# ---------------------------------------------------------------------------
# Replenishment simulation: turn a demand forecast into an order-up-to
# policy, then simulate stock day / stock out KPIs from actual demand.
# ---------------------------------------------------------------------------

def simulate_replenishment(actual: np.ndarray, forecast: np.ndarray, opening_stock: float):
    """
    Order-up-to-level policy with a fixed lead time:
      target_level[t] = forecast[t] * SERVICE_COVERAGE_DAYS
      order placed at t arrives at t + LEAD_TIME_DAYS
      stock_out[t]    = unmet demand on day t (demand > available stock)
      stock_day[t]    = inventory still on shelf at end of day t beyond
                         what SERVICE_COVERAGE_DAYS of forecast demand needs
                         (i.e. excess/aging inventory)

    Returns a DataFrame with day-by-day inventory, stockouts, and excess
    stock, so the two slide KPIs can be aggregated from it.
    """
    n = len(actual)
    on_hand = np.zeros(n)
    incoming = np.zeros(n + LEAD_TIME_DAYS)
    stock_out_units = np.zeros(n)
    stock_out_day = np.zeros(n, dtype=bool)
    excess_units = np.zeros(n)

    stock = opening_stock
    for t in range(n):
        stock += incoming[t]

        sold = min(stock, actual[t])
        unmet = actual[t] - sold
        stock -= sold

        stock_out_units[t] = unmet
        stock_out_day[t] = unmet > 0
        on_hand[t] = stock

        target_level = max(forecast[t], 0) * SERVICE_COVERAGE_DAYS
        excess_units[t] = max(stock - target_level, 0)

        order_qty = max(target_level - stock, 0)
        if t + LEAD_TIME_DAYS < len(incoming):
            incoming[t + LEAD_TIME_DAYS] += order_qty

    return pd.DataFrame(
        {
            "on_hand": on_hand,
            "stock_out_units": stock_out_units,
            "stock_out_day": stock_out_day,
            "excess_units": excess_units,
        }
    )


def summarize_kpis(sim: pd.DataFrame, label: str) -> dict:
    return {
        "policy": label,
        "stock_out_rate_pct": round(100 * sim["stock_out_day"].mean(), 1),
        "avg_stock_day_units": round(sim["excess_units"].mean(), 1),
        "total_stock_out_units": round(sim["stock_out_units"].sum(), 1),
    }


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------

def plot_actual_vs_predicted(dates, actual, xgb_pred, naive_pred, path):
    plt.figure(figsize=(11, 5))
    plt.plot(dates, actual, label="Actual demand", color="#1f2937", linewidth=1.6)
    plt.plot(dates, xgb_pred, label="XGBoost forecast", color="#2563eb", linewidth=1.6)
    plt.plot(dates, naive_pred, label="Naive (7-day avg) forecast", color="#f59e0b",
              linestyle="--", linewidth=1.3)
    plt.title(f"Demand forecast vs actual — {DEMO_STORE} / {DEMO_SKU} (test period)")
    plt.xlabel("Date")
    plt.ylabel("Units sold")
    plt.legend()
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def plot_feature_importance(model: XGBRegressor, feature_names: list[str], path: str):
    importances = model.feature_importances_
    order = np.argsort(importances)
    plt.figure(figsize=(8, 5))
    plt.barh(np.array(feature_names)[order], importances[order], color="#2563eb")
    plt.title("XGBoost feature importance — demand forecast model")
    plt.xlabel("Importance")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def plot_kpi_comparison(kpi_naive: dict, kpi_xgb: dict, path: str):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))

    labels = ["Naive", "XGBoost"]
    stock_out = [kpi_naive["stock_out_rate_pct"], kpi_xgb["stock_out_rate_pct"]]
    stock_day = [kpi_naive["avg_stock_day_units"], kpi_xgb["avg_stock_day_units"]]
    colors = ["#f59e0b", "#2563eb"]

    axes[0].bar(labels, stock_out, color=colors)
    axes[0].set_title("Stock out rate (%)")
    axes[0].set_ylabel("% of days with unmet demand")
    for i, v in enumerate(stock_out):
        axes[0].text(i, v, f"{v}%", ha="center", va="bottom")

    axes[1].bar(labels, stock_day, color=colors)
    axes[1].set_title("Avg excess stock ('stock day') units")
    axes[1].set_ylabel("Units of excess inventory / day")
    for i, v in enumerate(stock_day):
        axes[1].text(i, v, f"{v}", ha="center", va="bottom")

    fig.suptitle(f"Replenishment KPIs — {DEMO_STORE} / {DEMO_SKU} (test period)")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("1. Generating synthetic sales history (sales fact / item / promo / store profile)...")
    history = generate_sales_history()
    history.to_csv(os.path.join(OUTPUT_DIR, "sales_history.csv"), index=False)
    print(f"   {len(history):,} rows across {history['store_id'].nunique()} stores x "
          f"{history['sku_id'].nunique()} SKUs")

    print("2. Feature extraction (calendar + lag/rolling-mean features)...")
    features = build_features(history)

    print("3. Chronological train/test split + training XGBoost demand model...")
    train, test = chronological_split(features)
    model = XGBRegressor(
        n_estimators=400,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="reg:squarederror",
        random_state=42,
    )
    model.fit(train[FEATURE_COLS], train[TARGET_COL])

    test = test.copy()
    test["xgb_pred"] = np.clip(model.predict(test[FEATURE_COLS]), 0, None)
    test["naive_pred"] = test["rolling_mean_7"]  # naive baseline: last 7-day average

    mae_xgb = mean_absolute_error(test[TARGET_COL], test["xgb_pred"])
    rmse_xgb = np.sqrt(mean_squared_error(test[TARGET_COL], test["xgb_pred"]))
    mae_naive = mean_absolute_error(test[TARGET_COL], test["naive_pred"])
    rmse_naive = np.sqrt(mean_squared_error(test[TARGET_COL], test["naive_pred"]))

    print(f"   Forecast accuracy on test set ({len(test):,} rows):")
    print(f"     XGBoost : MAE={mae_xgb:.2f}  RMSE={rmse_xgb:.2f}")
    print(f"     Naive   : MAE={mae_naive:.2f}  RMSE={rmse_naive:.2f}")

    print("4. Simulating replenishment (order-up-to policy) on one store/SKU for the charts...")
    demo = test[(test["store_id"] == DEMO_STORE) & (test["sku_id"] == DEMO_SKU)].sort_values("date")
    opening_stock = demo["rolling_mean_7"].iloc[0] * SERVICE_COVERAGE_DAYS

    sim_xgb = simulate_replenishment(demo[TARGET_COL].to_numpy(), demo["xgb_pred"].to_numpy(), opening_stock)
    sim_naive = simulate_replenishment(demo[TARGET_COL].to_numpy(), demo["naive_pred"].to_numpy(), opening_stock)

    kpi_xgb = summarize_kpis(sim_xgb, "XGBoost")
    kpi_naive = summarize_kpis(sim_naive, "Naive")
    print(f"   XGBoost policy : {kpi_xgb}")
    print(f"   Naive policy   : {kpi_naive}")

    metrics = {
        "forecast_accuracy": {
            "xgboost": {"mae": round(mae_xgb, 2), "rmse": round(rmse_xgb, 2)},
            "naive_7day_avg": {"mae": round(mae_naive, 2), "rmse": round(rmse_naive, 2)},
        },
        "replenishment_kpis": {"xgboost": kpi_xgb, "naive": kpi_naive},
        "demo_store": DEMO_STORE,
        "demo_sku": DEMO_SKU,
    }
    with open(os.path.join(OUTPUT_DIR, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    demo_series = pd.DataFrame(
        {
            "date": demo["date"].dt.strftime("%Y-%m-%d").to_numpy(),
            "actual_units_sold": demo[TARGET_COL].to_numpy(),
            "xgboost_forecast": demo["xgb_pred"].round(1).to_numpy(),
            "naive_forecast": demo["naive_pred"].round(1).to_numpy(),
            "xgboost_on_hand": sim_xgb["on_hand"].round(1).to_numpy(),
            "naive_on_hand": sim_naive["on_hand"].round(1).to_numpy(),
            "xgboost_stock_out_day": sim_xgb["stock_out_day"].to_numpy(),
            "naive_stock_out_day": sim_naive["stock_out_day"].to_numpy(),
        }
    )
    demo_series.to_csv(os.path.join(OUTPUT_DIR, "demo_series.csv"), index=False)

    importance_df = pd.DataFrame(
        {"feature": FEATURE_COLS, "importance": model.feature_importances_}
    ).sort_values("importance", ascending=False)
    importance_df.to_csv(os.path.join(OUTPUT_DIR, "feature_importance.csv"), index=False)

    print("5. Rendering charts to ml-demo/output/ ...")
    plot_actual_vs_predicted(
        demo["date"], demo[TARGET_COL], demo["xgb_pred"], demo["naive_pred"],
        os.path.join(OUTPUT_DIR, "actual_vs_predicted.png"),
    )
    plot_feature_importance(model, FEATURE_COLS, os.path.join(OUTPUT_DIR, "feature_importance.png"))
    plot_kpi_comparison(kpi_naive, kpi_xgb, os.path.join(OUTPUT_DIR, "kpi_comparison.png"))

    print("Done. See ml-demo/output/*.png and metrics.json")


if __name__ == "__main__":
    main()
