# Continuous Dyeing Redye Rate Forecast

Synthetic data generation and an XGBoost forecasting model for the redye rate
(the % of a batch that fails first-pass shade matching and must be redyed) on
a continuous pad-steam textile dyeing line.

This is a standalone Python experiment, independent of the Next.js app in the
rest of this repo.

## Contents

- `generate_data.py` — simulates 4 dyeing machines running sequential batches
  (~1500 batches each) with realistic process variables (dye concentration,
  pH, liquor ratio, pad speed, steam/curing temperature and time, dye-bath
  age, machine maintenance state, shift, operator experience, ambient
  conditions, etc). `redye_rate` is derived from deviations in these
  variables plus AR(1)-style persistence, so a machine's condition carries
  over from batch to batch — the same way defect rates drift on a real line.
- `train_xgboost.py` — builds forecasting features (lag-1/2/3/5 and rolling
  means of past redye rate, time-of-day/day-of-week, plus the process
  variables), does a **chronological** train/test split (no shuffling — the
  model never sees future batches while training), fits an `XGBRegressor`,
  and reports RMSE/MAE/R2 against a naive "last batch repeats" baseline.
- `plot_results.py` — renders actual-vs-forecast and feature-importance
  charts from the saved outputs.

## Usage

```bash
pip install -r requirements.txt
python generate_data.py     # -> data/continuous_dyeing_data.csv
python train_xgboost.py     # -> output/xgb_redye_model.json, metrics.json, test_predictions.csv
python plot_results.py      # -> output/actual_vs_predicted.png, feature_importances.png
```

`data/` and `output/` are generated artifacts (gitignored) — regenerate them
by running the scripts above.

## Typical result

On the synthetic dataset, XGBoost reaches R2 ≈ 0.82 and roughly halves the
RMSE of the naive "next batch = last batch" baseline. The dominant drivers
are shade depth (darker shades are harder to match), the redye rate of the
previous batch (machine/bath condition persistence), whether a shade/fabric
change just occurred (dye-bath contamination risk), and dye-bath age.
