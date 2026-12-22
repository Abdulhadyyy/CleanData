import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "samples"
OUTPUT = Path(os.getenv("OUTPUT_DIR", ROOT / "outputs")).resolve()
UPLOAD = Path(os.getenv("UPLOAD_DIR", ROOT / "uploads")).resolve()
MAX_BYTES = 5 * 1024**2
MAX_ROWS = 10000
MAX_COLUMNS = 80
MAX_CELLS = 200000
