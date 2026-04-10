import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DEFAULT_INPUT_PATH, DEFAULT_LOG_PATH, DEFAULT_OUTPUT_DIR, DEFAULT_REPORT_PATH
from src.logging_utils import setup_logging
from src.pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run telematics cleaning, normalization, and enrichment pipeline"
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_PATH, help="Raw feed path (.csv or .jsonl)")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="Processed output directory")
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT_PATH, help="Quality report JSON path")
    parser.add_argument("--log-file", type=Path, default=DEFAULT_LOG_PATH, help="Pipeline log file path")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logger = setup_logging(args.log_file)

    report = run_pipeline(args.input, args.output_dir, args.report)
    logger.info("Pipeline completed successfully")
    logger.info("Run summary: %s", report)
    print(f"Pipeline completed successfully. Logs: {args.log_file}")
    print(report)


if __name__ == "__main__":
    main()
