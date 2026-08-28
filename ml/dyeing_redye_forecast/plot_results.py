"""Plot evaluation charts from the artifacts saved by train_xgboost.py."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

OUTPUT_DIR = "output"


def main() -> None:
    preds = pd.read_csv(f"{OUTPUT_DIR}/test_predictions.csv", parse_dates=["timestamp"])
    importances = pd.read_csv(f"{OUTPUT_DIR}/feature_importances.csv", index_col=0)

    fig, ax = plt.subplots(figsize=(10, 4))
    for machine_id, group in preds.groupby("machine_id"):
        ax.plot(group["timestamp"], group["redye_rate"], label=f"{machine_id} actual", alpha=0.6)
        ax.plot(group["timestamp"], group["predicted_redye_rate"], "--", label=f"{machine_id} forecast", alpha=0.8)
    ax.set_xlabel("Time")
    ax.set_ylabel("Redye rate (%)")
    ax.set_title("Actual vs. forecast redye rate (test period)")
    ax.legend(fontsize=7, ncol=2)
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/actual_vs_predicted.png", dpi=150)

    fig, ax = plt.subplots(figsize=(7, 5))
    importances.sort_values("importance").plot.barh(ax=ax, legend=False)
    ax.set_xlabel("Importance")
    ax.set_title("Top feature importances (XGBoost)")
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/feature_importances.png", dpi=150)

    print(f"Saved charts to {OUTPUT_DIR}/actual_vs_predicted.png and {OUTPUT_DIR}/feature_importances.png")


if __name__ == "__main__":
    main()
