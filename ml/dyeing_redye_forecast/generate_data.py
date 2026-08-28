"""
Synthetic data generator for a continuous (pad-steam) textile dyeing line.

Simulates sequential production batches across several dyeing machines and
computes a `redye_rate` (% of the batch that fails first-pass shade matching
and must be redyed) as a function of process settings, dye-bath condition,
machine wear, and ambient conditions. The target carries autocorrelation
(machine condition persists from batch to batch), which is what makes it a
genuine *forecasting* problem rather than a plain regression on instantaneous
settings.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

RNG_SEED = 42
N_MACHINES = 4
BATCHES_PER_MACHINE = 1500
BATCH_INTERVAL_MIN = 18  # avg minutes per batch on a continuous line

FABRIC_TYPES = ["Cotton", "Polyester", "CVC", "Cotton-Lycra"]
SHADE_DEPTHS = ["Light", "Medium", "Dark", "Extra Dark"]
SHIFTS = ["Morning", "Afternoon", "Night"]

# Optimal process targets per fabric type (used to compute deviation penalties)
OPTIMAL_PH = {"Cotton": 11.0, "CVC": 10.5, "Cotton-Lycra": 10.5, "Polyester": 5.0}
OPTIMAL_CURING_TEMP = {"Cotton": 150.0, "CVC": 160.0, "Cotton-Lycra": 155.0, "Polyester": 190.0}
SHADE_BASE_RISK = {"Light": 1.0, "Medium": 2.0, "Dark": 4.0, "Extra Dark": 6.5}


def _shift_for_hour(hour: int) -> str:
    if 6 <= hour < 14:
        return "Morning"
    if 14 <= hour < 22:
        return "Afternoon"
    return "Night"


def simulate_machine(machine_id: str, n_batches: int, start_time: pd.Timestamp, rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    t = start_time
    prev_redye = rng.uniform(2, 6)
    days_since_maintenance = rng.integers(0, 5)
    current_fabric = rng.choice(FABRIC_TYPES)
    current_shade = rng.choice(SHADE_DEPTHS)

    for i in range(n_batches):
        # Maintenance happens roughly every ~40 batches (a few days of continuous running)
        if rng.random() < 1 / 40:
            days_since_maintenance = 0
        else:
            days_since_maintenance += BATCH_INTERVAL_MIN / (60 * 24)

        # Occasional style/shade changes (source of dye-bath contamination risk)
        shade_change = 0
        if rng.random() < 0.08:
            new_fabric = rng.choice(FABRIC_TYPES)
            new_shade = rng.choice(SHADE_DEPTHS)
            if new_fabric != current_fabric or new_shade != current_shade:
                shade_change = 1
            current_fabric, current_shade = new_fabric, new_shade

        fabric_type = current_fabric
        shade_depth = current_shade

        target_dye_conc = rng.uniform(8, 45) if shade_depth in ("Dark", "Extra Dark") else rng.uniform(2, 15)
        dosing_error_pct = rng.normal(0, 0.03 + 0.01 * (days_since_maintenance / 5))
        actual_dye_conc = max(0.1, target_dye_conc * (1 + dosing_error_pct))

        liquor_ratio = rng.uniform(1.0, 1.2) if fabric_type != "Polyester" else rng.uniform(8, 12)
        pad_pressure = rng.normal(3.0, 0.3)
        pad_speed = rng.uniform(40, 80)

        ph_target = OPTIMAL_PH[fabric_type]
        ph_dyebath = rng.normal(ph_target, 0.25 + 0.05 * (days_since_maintenance / 5))

        salt_gpl = rng.uniform(20, 80) if fabric_type != "Polyester" else 0.0
        soda_ash_gpl = rng.uniform(5, 20) if fabric_type != "Polyester" else 0.0

        steam_temp = rng.normal(102, 1.5)
        steam_time = rng.uniform(45, 90)

        curing_target = OPTIMAL_CURING_TEMP[fabric_type]
        curing_temp = rng.normal(curing_target, 3 + 1.5 * (days_since_maintenance / 5))
        curing_time = rng.uniform(30, 60)

        dyebath_age_min = (i % 30) * BATCH_INTERVAL_MIN  # bath refreshed roughly every 30 batches

        ambient_temp = rng.normal(28, 3)
        ambient_humidity = np.clip(rng.normal(65, 10), 30, 95)

        operator_experience = rng.choice([0.5, 2, 5, 10, 15], p=[0.1, 0.2, 0.3, 0.25, 0.15])
        fabric_gsm = rng.uniform(100, 260)

        hour = t.hour
        shift = _shift_for_hour(hour)

        # --- redye_rate model -------------------------------------------------
        conc_error = abs(actual_dye_conc - target_dye_conc) / target_dye_conc
        ph_error = abs(ph_dyebath - ph_target)
        speed_dwell_mismatch = max(0.0, pad_speed - (steam_time * 0.9))
        curing_error = abs(curing_temp - curing_target)
        bath_age_risk = dyebath_age_min / 60.0
        maintenance_risk = days_since_maintenance
        experience_relief = np.log1p(operator_experience)
        humidity_error = abs(ambient_humidity - 60) / 10.0

        instantaneous_risk = (
            1.5
            + conc_error * 45
            + ph_error * 7
            + speed_dwell_mismatch * 0.08
            + curing_error * 0.5
            + bath_age_risk * 0.6
            + maintenance_risk * 0.9
            + shade_change * 5.0
            + SHADE_BASE_RISK[shade_depth]
            + humidity_error * 0.6
            - experience_relief * 1.2
            + rng.normal(0, 1.5)
        )
        instantaneous_risk = max(0.0, instantaneous_risk)

        # Machine condition carries over batch-to-batch (AR(1)-style persistence)
        redye_rate = 0.35 * prev_redye + 0.65 * instantaneous_risk
        redye_rate = float(np.clip(redye_rate, 0, 100))
        prev_redye = redye_rate

        rows.append(
            {
                "timestamp": t,
                "machine_id": machine_id,
                "batch_id": f"{machine_id}-{i:05d}",
                "shift": shift,
                "fabric_type": fabric_type,
                "fabric_gsm": round(fabric_gsm, 1),
                "shade_depth": shade_depth,
                "target_dye_conc_gpl": round(target_dye_conc, 2),
                "actual_dye_conc_gpl": round(actual_dye_conc, 2),
                "liquor_ratio": round(liquor_ratio, 2),
                "pad_pressure_bar": round(pad_pressure, 2),
                "pad_speed_mpm": round(pad_speed, 1),
                "ph_dyebath": round(ph_dyebath, 2),
                "salt_gpl": round(salt_gpl, 1),
                "soda_ash_gpl": round(soda_ash_gpl, 1),
                "steam_temp_c": round(steam_temp, 1),
                "steam_time_sec": round(steam_time, 1),
                "curing_temp_c": round(curing_temp, 1),
                "curing_time_sec": round(curing_time, 1),
                "dyebath_age_min": dyebath_age_min,
                "days_since_maintenance": round(days_since_maintenance, 2),
                "ambient_temp_c": round(ambient_temp, 1),
                "ambient_humidity_pct": round(ambient_humidity, 1),
                "operator_experience_yrs": operator_experience,
                "shade_change_flag": shade_change,
                "redye_rate": round(redye_rate, 2),
            }
        )

        t = t + pd.Timedelta(minutes=BATCH_INTERVAL_MIN)

    return pd.DataFrame(rows)


def main() -> None:
    rng = np.random.default_rng(RNG_SEED)
    start = pd.Timestamp("2025-01-01 06:00:00")

    frames = []
    for m in range(N_MACHINES):
        machine_id = f"M{m + 1}"
        machine_rng = np.random.default_rng(RNG_SEED + m)
        frames.append(simulate_machine(machine_id, BATCHES_PER_MACHINE, start, machine_rng))

    df = pd.concat(frames, ignore_index=True)
    df = df.sort_values(["timestamp", "machine_id"]).reset_index(drop=True)

    out_path = "data/continuous_dyeing_data.csv"
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} rows -> {out_path}")
    print(df["redye_rate"].describe())


if __name__ == "__main__":
    main()
