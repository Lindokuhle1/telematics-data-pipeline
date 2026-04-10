from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT_PATH = PROJECT_ROOT / "data" / "raw" / "sample_telematics.jsonl"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
DEFAULT_REPORT_PATH = PROJECT_ROOT / "data" / "processed" / "quality_report.json"
DEFAULT_LOG_PATH = PROJECT_ROOT / "data" / "logs" / "pipeline.log"
