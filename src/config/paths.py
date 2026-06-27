from pathlib import Path
import os

from dotenv import load_dotenv

load_dotenv()

DATA_ROOT = Path(os.environ.get("DATA_ROOT", "data")).resolve()
print("DATA_ROOT =", DATA_ROOT)
