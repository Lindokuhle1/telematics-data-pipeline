from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


def _load_csv_as_table(connection: sqlite3.Connection, csv_path: Path, table_name: str) -> None:
    df = pd.read_csv(csv_path)
    df.to_sql(table_name, connection, if_exists="replace", index=False)


def run_sql_models(processed_dir: Path, sql_dir: Path, marts_output_dir: Path) -> None:
    marts_output_dir.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(":memory:") as connection:
        _load_csv_as_table(
            connection,
            processed_dir / "telematics_cleaned_enriched.csv",
            "telematics_cleaned_enriched",
        )

        staging_path = sql_dir / "staging" / "stg_telematics.sql"
        with staging_path.open("r", encoding="utf-8") as handle:
            stage_sql = handle.read()
        connection.executescript(stage_sql)

        for model in ["mart_device_daily", "mart_device_monthly"]:
            model_path = sql_dir / "marts" / f"{model}.sql"
            with model_path.open("r", encoding="utf-8") as handle:
                model_sql = handle.read()
            model_df = pd.read_sql_query(model_sql, connection)
            model_df.to_csv(marts_output_dir / f"{model}.csv", index=False)
