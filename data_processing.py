from pathlib import Path
import runpy


SCRIPT_PATH = Path(__file__).parent / "data" / "processed" / "data_processing.py"


if not SCRIPT_PATH.exists():
    raise FileNotFoundError(f"Expected processing script at {SCRIPT_PATH}")


runpy.run_path(str(SCRIPT_PATH), run_name="__main__")