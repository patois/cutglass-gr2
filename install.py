"""Install or verify a locally built Cutglass bundle."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/'tools/bundle.py'),run_name='__main__')
