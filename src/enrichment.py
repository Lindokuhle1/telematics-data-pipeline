import pandas as pd


def enrich_records(df: pd.DataFrame) -> pd.DataFrame:
    enriched = df.copy().sort_values(["device_id", "timestamp"])

    enriched["event_date"] = enriched["timestamp"].dt.date
    enriched["hour_of_day"] = enriched["timestamp"].dt.hour
    enriched["day_of_week"] = enriched["timestamp"].dt.day_name()

    enriched["grid_key"] = (
        enriched["latitude"].round(2).astype("string")
        + ":"
        + enriched["longitude"].round(2).astype("string")
    )

    enriched["speed_delta"] = enriched.groupby("device_id")["speed_kph"].diff().fillna(0)
    enriched["idle_flag"] = enriched["speed_kph"].fillna(0) < 3
    enriched["harsh_brake_flag"] = enriched["speed_delta"] <= -15

    gap_seconds = (
        enriched.groupby("device_id")["timestamp"]
        .diff()
        .dt.total_seconds()
        .fillna(0)
    )
    enriched["trip_break"] = (gap_seconds > 1800).astype(int)
    enriched["trip_id"] = enriched.groupby("device_id")["trip_break"].cumsum() + 1

    return enriched


def build_device_summary(df: pd.DataFrame) -> pd.DataFrame:
    summary = (
        df.groupby("device_id", as_index=False)
        .agg(
            samples=("device_id", "count"),
            avg_speed_kph=("speed_kph", "mean"),
            avg_temperature_c=("temperature_c", "mean"),
            peak_speed_kph=("speed_kph", "max"),
            harsh_brakes=("harsh_brake_flag", "sum"),
        )
        .round({
            "avg_speed_kph": 3,
            "avg_temperature_c": 3,
            "peak_speed_kph": 3,
        })
    )

    return summary
