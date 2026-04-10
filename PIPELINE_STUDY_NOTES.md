# Pipeline Study Notes

These notes are for learning this specific telematics pipeline implementation.

## 1) Big Picture

The project is an ETL flow with an additional SQL analytics layer:

1. Ingest raw feed (`.jsonl` or `.csv`)
2. Normalize columns and units
3. Clean and validate records
4. Enrich with analytics columns
5. Export processed CSV outputs + quality report
6. Build SQL staging/marts for downstream analytics

Main orchestration path:

- `scripts/run_pipeline.py` -> `src/pipeline.py`
- `scripts/run_scheduled_pipeline.py` -> `src/orchestrator.py` -> `src/pipeline.py`
- `scripts/run_sql_models.py` -> `src/sql_runner.py` -> SQL models

## 2) Read Files In This Order

1. `src/pipeline.py`
- This is the central ETL runner.
- It calls each stage in order and logs progress.

2. `src/io_utils.py`
- Learn how raw input is loaded and outputs are saved.
- Key output files:
  - `data/processed/telematics_cleaned_enriched.csv`
  - `data/processed/device_monthly_summary.csv`
  - `data/processed/quality_report.json`

3. `src/normalization.py`
- Maps aliases (e.g., `deviceId` -> `device_id`, `ts` -> `timestamp`).
- Performs unit conversions if needed:
  - `speed_mps` -> `speed_kph`
  - `temperature_f` -> `temperature_c`
- Ensures required columns exist.

4. `src/cleaning.py`
- Parses timestamps to UTC.
- Coerces numeric fields.
- Drops invalid records missing `device_id` or `timestamp`.
- Applies range checks and clipping:
  - latitude: -90 to 90
  - longitude: -180 to 180
  - speed_kph: 0 to 220
  - temperature_c: -40 to 120
- Sorts and deduplicates by (`device_id`, `timestamp`).

5. `src/enrichment.py`
- Adds:
  - `event_date`, `hour_of_day`, `day_of_week`
  - `grid_key` (rounded lat/lon key)
  - `speed_delta`, `idle_flag`, `harsh_brake_flag`
  - `trip_id` based on >30 min gap logic
- Also builds `device_monthly_summary` metrics.

6. `src/quality.py`
- Generates a quality report with record counts, duplicates, and missing values.

7. `src/orchestrator.py`
- One-time run helper and daemon scheduler (`hourly`, `daily`, `monthly`).

8. `src/sql_runner.py` + `sql/`
- Loads processed CSV into in-memory SQLite.
- Runs `sql/staging/stg_telematics.sql`.
- Runs mart SQL:
  - `sql/marts/mart_device_daily.sql`
  - `sql/marts/mart_device_monthly.sql`
- Exports marts to `data/marts/`.

## 3) Data Contract (Li-ion Version)

Expected core fields after normalization:

- `device_id`
- `timestamp`
- `latitude`
- `longitude`
- `speed_kph`
- `odometer_km`
- `temperature_c`
- `battery_voltage`
- `pack_current`

Raw sample file currently reflects Li-ion telemetry (no fuel field):

- `data/raw/sample_telematics.jsonl`

## 4) Logging You Should Watch

Default log file:

- `data/logs/pipeline.log`

How logging is set up:

- `src/logging_utils.py`

Each run logs:

- Start/end of pipeline
- Record counts per stage
- Output/report write locations
- Summary report values

## 5) Commands To Practice

Run pipeline once:

```bash
python scripts/run_pipeline.py
```

Run pipeline with custom log file:

```bash
python scripts/run_pipeline.py --log-file data/logs/my_study_run.log
```

Run scheduled once via orchestrator:

```bash
python scripts/run_scheduled_pipeline.py --mode once
```

Run daemon scheduler:

```bash
python scripts/run_scheduled_pipeline.py --mode daemon --frequency daily
```

Run SQL layer:

```bash
python scripts/run_sql_models.py
```

## 6) Output Artifacts To Inspect

After pipeline:

- `data/processed/telematics_cleaned_enriched.csv`
- `data/processed/device_monthly_summary.csv`
- `data/processed/quality_report.json`
- `data/logs/pipeline.log`

After SQL models:

- `data/marts/mart_device_daily.csv`
- `data/marts/mart_device_monthly.csv`

## 7) Understanding Key Logic Quickly

Trip logic:

- For each `device_id`, sort by time.
- Compute time gap to previous row.
- If gap > 1800 seconds, mark a trip break.
- `trip_id` is cumulative trip breaks + 1.

Harsh braking logic:

- `speed_delta = current speed - previous speed`
- `harsh_brake_flag = speed_delta <= -15`

Idle logic:

- `idle_flag = speed_kph < 3`

## 8) Mini Study Exercises

1. Add 2 extra raw records for an existing vehicle with a 40-minute gap.
- Re-run pipeline.
- Confirm `trip_id` increments in `telematics_cleaned_enriched.csv`.

2. Add one record with invalid latitude (e.g., 999).
- Re-run pipeline.
- Confirm cleaning handles/removes invalid geolocation rows.

3. Add one record with speed above 220.
- Re-run pipeline.
- Confirm speed is clipped to 220.

4. Run SQL models and compare daily vs monthly marts.
- Explain why `samples` and averages differ by grain.

## 9) Interview-Style Summary

If asked to explain this pipeline in under 1 minute:

- "It is a Python ETL pipeline for telematics data. We ingest JSONL/CSV feeds, normalize schema and units, clean and validate records, enrich with temporal and behavior features, and publish processed datasets plus a quality report. Then we run a SQL staging + mart layer in SQLite to generate daily and monthly analytics outputs. The runner supports one-time and scheduled modes, and each run writes structured logs for operational monitoring."
