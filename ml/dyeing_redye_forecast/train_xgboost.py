"""
Forecast the redye rate of a continuous dyeing line with XGBoost.

Loads the synthetic dataset produced by generate_data.py, builds lag/rolling
forecasting features per machine, does a chronological (not shuffled)
train/test split, fits an XGBRegressor, and reports evaluation metrics plus
feature importances.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor

DATA_PATH = "data/continuous_dyeing_data.csv"
TEST_FRACTION = 0.2
LAGS = (1, 2, 3, 5)
ROLLING_WINDOWS = (3, 5, 10)

CATEGORICAL_COLS = ["machine_id", "shift", "fabric_type", "shade_depth"]
NUMERIC_COLS = [
    "fabric_gsm",
    "target_dye_conc_gpl",
    "actual_dye_conc_gpl",
    "liquor_ratio",
    "pad_pressure_bar",
    "pad_speed_mpm",
    "ph_dyebath",
    "salt_gpl",
    "soda_ash_gpl",
    "steam_temp_c",
    "steam_time_sec",
    "curing_temp_c",
    "curing_time_sec",
    "dyebath_age_min",
    "days_since_maintenance",
    "ambient_temp_c",
    "ambient_humidity_pct",
    "operator_experience_yrs",
    "shade_change_flag",
]


def add_forecast_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(["machine_id", "timestamp"]).copy()
    grouped = df.groupby("machine_id")["redye_rate"]

    for lag in LAGS:
        df[f"redye_rate_lag{lag}"] = grouped.shift(lag)

    for window in ROLLING_WINDOWS:
        df[f"redye_rate_roll_mean{window}"] = (
            grouped.shift(1).rolling(window).mean().reset_index(level=0, drop=True)
        )

    df["hour"] = pd.to_datetime(df["timestamp"]).dt.hour
    df["day_of_week"] = pd.to_datetime(df["timestamp"]).dt.dayofweek

    df = df.dropna().reset_index(drop=True)
    return df


def main() -> None:
    df = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
    df = add_forecast_features(df)

    lag_cols = [f"redye_rate_lag{lag}" for lag in LAGS]
    roll_cols = [f"redye_rate_roll_mean{w}" for w in ROLLING_WINDOWS]
    feature_cols = NUMERIC_COLS + lag_cols + roll_cols + ["hour", "day_of_week"]

    X = pd.get_dummies(df[feature_cols + CATEGORICAL_COLS], columns=CATEGORICAL_COLS)
    y = df["redye_rate"]

    # Chronological split: this is a forecast, so the model must never see
    # future batches during training.
    df_sorted = df.sort_values("timestamp")
    split_idx = int(len(df_sorted) * (1 - TEST_FRACTION))
    cutoff_time = df_sorted.iloc[split_idx]["timestamp"]

    train_mask = df["timestamp"] < cutoff_time
    test_mask = ~train_mask

    X_train, X_test = X[train_mask], X[test_mask]
    y_train, y_test = y[train_mask], y[test_mask]

    model = XGBRegressor(
        n_estimators=400,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_lambda=1.0,
        random_state=42,
        n_jobs=-1,
        eval_metric="rmse",
    )
    model.fit(
        X_train,
        y_train,
        eval_set=[(X_test, y_test)],
        verbose=False,
    )

    preds = model.predict(X_test)
    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
    mae = float(mean_absolute_error(y_test, preds))
    r2 = float(r2_score(y_test, preds))

    # Naive baseline: "next batch redye rate = last batch redye rate"
    naive_preds = df.loc[test_mask, "redye_rate_lag1"]
    naive_rmse = float(np.sqrt(mean_squared_error(y_test, naive_preds)))

    print(f"Train rows: {len(X_train)}, Test rows: {len(X_test)}")
    print(f"Cutoff timestamp: {cutoff_time}")
    print(f"XGBoost   RMSE: {rmse:.3f}  MAE: {mae:.3f}  R2: {r2:.3f}")
    print(f"Naive lag-1 RMSE: {naive_rmse:.3f}")

    importances = (
        pd.Series(model.feature_importances_, index=X.columns)
        .sort_values(ascending=False)
        .head(15)
    )
    print("\nTop 15 feature importances:")
    print(importances)

    model.save_model("output/xgb_redye_model.json")
    importances.to_csv("output/feature_importances.csv", header=["importance"])

    metrics = {
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "cutoff_timestamp": str(cutoff_time),
        "rmse": rmse,
        "mae": mae,
        "r2": r2,
        "naive_lag1_rmse": naive_rmse,
    }
    with open("output/metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    results = df.loc[test_mask, ["timestamp", "machine_id", "batch_id", "redye_rate"]].copy()
    results["predicted_redye_rate"] = preds
    results.to_csv("output/test_predictions.csv", index=False)

    print("\nSaved model, metrics, and predictions to output/")


if __name__ == "__main__":
    main()
