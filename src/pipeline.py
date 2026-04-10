from pathlib import Path
import logging

from .cleaning import clean_records
from .enrichment import enrich_records
from .io_utils import load_raw_feed, save_json_report, save_outputs
from .normalization import normalize_columns
from .quality import build_quality_report


logger = logging.getLogger(__name__)


def run_pipeline(input_path: Path, output_dir: Path, report_path: Path) -> dict:
    logger.info("Pipeline started | input=%s output_dir=%s report=%s", input_path, output_dir, report_path)

    raw_df = load_raw_feed(input_path)
    logger.info("Loaded raw feed | records=%s columns=%s", len(raw_df), list(raw_df.columns))

    normalized_df = normalize_columns(raw_df)
    logger.info("Normalized columns | records=%s", len(normalized_df))

    cleaned_df = clean_records(normalized_df)
    logger.info("Cleaned records | records=%s", len(cleaned_df))

    enriched_df = enrich_records(cleaned_df)
    logger.info("Enriched records | records=%s", len(enriched_df))

    save_outputs(enriched_df, output_dir)
    logger.info("Saved processed outputs to %s", output_dir)

    report = build_quality_report(raw_df=raw_df, processed_df=enriched_df)
    save_json_report(report, report_path)
    logger.info("Saved quality report to %s", report_path)
    logger.info("Pipeline completed successfully | processed_records=%s", report.get("processed_records"))
    return report
