import pandas as pd


def clean_records(df: pd.DataFrame) -> pd.DataFrame:
    clean_df = df.copy()

    clean_df["timestamp"] = pd.to_datetime(clean_df["timestamp"], utc=True, errors="coerce")

    numeric_columns = [
        "latitude",
        "longitude",
        "speed_kph",
        "odometer_km",
        "temperature_c",
        "battery_voltage",
        "pack_current",
    ]
    for col in numeric_columns:
        clean_df[col] = pd.to_numeric(clean_df[col], errors="coerce")

    clean_df = clean_df.dropna(subset=["device_id", "timestamp"])

    clean_df = clean_df[(clean_df["latitude"].between(-90, 90)) | (clean_df["latitude"].isna())]
    clean_df = clean_df[(clean_df["longitude"].between(-180, 180)) | (clean_df["longitude"].isna())]

    clean_df["speed_kph"] = clean_df["speed_kph"].clip(lower=0, upper=220)
    clean_df["temperature_c"] = clean_df["temperature_c"].clip(lower=-40, upper=120)

    clean_df = clean_df.sort_values(["device_id", "timestamp"])
    clean_df = clean_df.drop_duplicates(subset=["device_id", "timestamp"], keep="last")

    return clean_df.reset_index(drop=True)
