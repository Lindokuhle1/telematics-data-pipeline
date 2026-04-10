import pandas as pd

COLUMN_ALIASES = {
    "deviceId": "device_id",
    "imei": "device_id",
    "ts": "timestamp",
    "time": "timestamp",
    "lat": "latitude",
    "lon": "longitude",
    "lng": "longitude",
    "speed": "speed_kph",
    "odometer": "odometer_km",
    "temp": "temperature_c",
}


def normalize_columns(raw_df: pd.DataFrame) -> pd.DataFrame:
    df = raw_df.rename(columns={k: v for k, v in COLUMN_ALIASES.items() if k in raw_df.columns}).copy()

    # If multiple source aliases exist in the same file (for example ts + time),
    # coalesce duplicate canonical columns into a single column.
    if df.columns.duplicated().any():
        duplicate_names = df.columns[df.columns.duplicated()].unique()
        for name in duplicate_names:
            duplicate_group = df.loc[:, df.columns == name]
            df[name] = duplicate_group.bfill(axis=1).iloc[:, 0]
        df = df.loc[:, ~df.columns.duplicated()]

    if "speed_mps" in df.columns and "speed_kph" not in df.columns:
        df["speed_kph"] = df["speed_mps"] * 3.6

    if "temperature_f" in df.columns and "temperature_c" not in df.columns:
        df["temperature_c"] = (df["temperature_f"] - 32.0) * 5.0 / 9.0

    required_columns = [
        "device_id",
        "timestamp",
        "latitude",
        "longitude",
        "speed_kph",
        "odometer_km",
        "temperature_c",
        "battery_voltage",
        "pack_current",
    ]

    for col in required_columns:
        if col not in df.columns:
            df[col] = pd.NA

    return df
