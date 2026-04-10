import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DEFAULT_OUTPUT_DIR
from src.sql_runner import run_sql_models


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run SQL staging and mart models")
    parser.add_argument("--processed-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--sql-dir", type=Path, default=PROJECT_ROOT / "sql")
    parser.add_argument("--marts-output", type=Path, default=PROJECT_ROOT / "data" / "marts")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_sql_models(
        processed_dir=args.processed_dir,
        sql_dir=args.sql_dir,
        marts_output_dir=args.marts_output,
    )
    print("SQL models completed")


if __name__ == "__main__":
    main()
