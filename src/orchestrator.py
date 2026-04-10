from __future__ import annotations

import time
import logging
from datetime import datetime, timezone
from pathlib import Path

from .pipeline import run_pipeline


logger = logging.getLogger(__name__)


def run_once(input_path: Path, output_dir: Path, report_path: Path) -> dict:
    return run_pipeline(input_path=input_path, output_dir=output_dir, report_path=report_path)


def run_forever(
    input_path: Path,
    output_dir: Path,
    report_path: Path,
    frequency: str = "daily",
) -> None:
    seconds_map = {
        "hourly": 3600,
        "daily": 86400,
        "monthly": 2592000,
    }
    if frequency not in seconds_map:
        raise ValueError("frequency must be one of: hourly, daily, monthly")

    interval_seconds = seconds_map[frequency]
    logger.info("Starting orchestration loop (%s, every %s seconds)", frequency, interval_seconds)

    while True:
        started_at = datetime.now(timezone.utc).isoformat()
        logger.info("[%s] Running pipeline job...", started_at)
        report = run_pipeline(input_path=input_path, output_dir=output_dir, report_path=report_path)
        logger.info("Job completed. Records processed: %s", report["processed_records"])
        logger.info("Sleeping for %s seconds", interval_seconds)
        time.sleep(interval_seconds)
