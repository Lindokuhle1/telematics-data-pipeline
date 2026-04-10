# Telematics Data Pipeline

Standalone project for designing and maintaining data pipelines that clean, normalize, and enrich raw telematics feeds for downstream analytics.

## What This Pipeline Does

- Ingests raw telematics feeds from `.jsonl` or `.csv`
- Normalizes inconsistent field names and units
- Cleans records (types, timestamps, range checks, dedupe)
- Enriches data with analytics-friendly columns
- Generates processed datasets and quality report

## Project Structure

```text
telematics-data-pipeline/
  data/
    raw/
      sample_telematics.jsonl
    processed/
  scripts/
    run_pipeline.py
    run_scheduled_pipeline.py
    run_sql_models.py
  sql/
    staging/
      stg_telematics.sql
    marts/
      mart_device_daily.sql
      mart_device_monthly.sql
  src/
    __init__.py
    config.py
    io_utils.py
    normalization.py
    cleaning.py
    enrichment.py
    quality.py
    pipeline.py
    orchestrator.py
    sql_runner.py
  requirements.txt
  README.md
```

## Enrichment Outputs

The enriched feed includes:

- `event_date`, `hour_of_day`, `day_of_week`
- `grid_key` for coarse geospatial grouping
- `speed_delta`
- `idle_flag`
- `harsh_brake_flag`
- `trip_id`

## Run

From `telematics-data-pipeline`:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_pipeline.py
```

Optional custom inputs:

```bash
python scripts/run_pipeline.py --input data/raw/sample_telematics.jsonl --output-dir data/processed --report data/processed/quality_report.json
```

Run with custom log output:

```bash
python scripts/run_pipeline.py --log-file data/logs/pipeline.log
```

## Scheduled Orchestration

One-time scheduled runner:

```bash
python scripts/run_scheduled_pipeline.py --mode once
```

Continuous daemon mode:

```bash
python scripts/run_scheduled_pipeline.py --mode daemon --frequency daily
```

Supported frequencies: `hourly`, `daily`, `monthly`.

## Pipeline Logs

- Default log file: `data/logs/pipeline.log`
- Logs are written to both console and file
- For scheduled mode, each run appends to the same log file

Custom log path for scheduled runner:

```bash
python scripts/run_scheduled_pipeline.py --mode once --log-file data/logs/pipeline_once.log
```

## SQL Layer For Downstream Analytics

This project includes a dbt-style SQL layer with staging and mart models.

Run SQL models after the pipeline outputs are generated:

```bash
python scripts/run_sql_models.py
```

Generated mart outputs:

- `data/marts/mart_device_daily.csv`
- `data/marts/mart_device_monthly.csv`

## Output Files

- `data/processed/telematics_cleaned_enriched.csv`
- `data/processed/quality_report.json`

## Typical Downstream Analytics Use Cases

- Monthly fleet performance trends
- Driver behavior analysis (speed patterns, idling, and harsh braking)
- Data quality and feed completeness monitoring
- Geospatial activity heatmaps via `grid_key`
