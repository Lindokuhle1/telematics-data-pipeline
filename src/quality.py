from __future__ import annotations

import pandas as pd


def build_quality_report(raw_df: pd.DataFrame, processed_df: pd.DataFrame) -> dict:
    duplicate_rows = int(
        raw_df.duplicated(subset=[c for c in ["device_id", "timestamp"] if c in raw_df.columns]).sum()
        if {"device_id", "timestamp"}.issubset(raw_df.columns)
        else 0
    )

    missing_counts = {
        column: int(processed_df[column].isna().sum())
        for column in [
            "latitude",
            "longitude",
            "speed_kph",
            "odometer_km",
            "temperature_c",
        ]
        if column in processed_df.columns
    }

    return {
        "raw_records": int(len(raw_df)),
        "processed_records": int(len(processed_df)),
        "dropped_records": int(len(raw_df) - len(processed_df)),
        "duplicate_candidates_in_raw": duplicate_rows,
        "devices_in_processed": int(processed_df["device_id"].nunique()) if "device_id" in processed_df.columns else 0,
        "missing_values_after_cleaning": missing_counts,
    }
