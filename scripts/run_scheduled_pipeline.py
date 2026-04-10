import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DEFAULT_INPUT_PATH, DEFAULT_LOG_PATH, DEFAULT_OUTPUT_DIR, DEFAULT_REPORT_PATH
from src.logging_utils import setup_logging
from src.orchestrator import run_forever, run_once


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run scheduled telematics pipeline jobs")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT_PATH)
    parser.add_argument("--log-file", type=Path, default=DEFAULT_LOG_PATH)
    parser.add_argument(
        "--frequency",
        default="daily",
        choices=["hourly", "daily", "monthly"],
        help="Schedule frequency",
    )
    parser.add_argument(
        "--mode",
        default="once",
        choices=["once", "daemon"],
        help="once = one run, daemon = continuous schedule loop",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logger = setup_logging(args.log_file)

    if args.mode == "once":
        report = run_once(args.input, args.output_dir, args.report)
        logger.info("One-time pipeline run completed")
        logger.info("Run summary: %s", report)
        print(f"One-time pipeline run completed. Logs: {args.log_file}")
        print(report)
    else:
        logger.info("Starting scheduled mode | frequency=%s", args.frequency)
        run_forever(args.input, args.output_dir, args.report, frequency=args.frequency)


if __name__ == "__main__":
    main()
