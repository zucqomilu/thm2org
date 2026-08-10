from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

HEADLESS = os.getenv("HEADLESS", "true") == "true"
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output/")

CONFIG_DIR = Path.home() / ".config" / "thm2org"
CONFIG_DIR.mkdir(parents=True, exist_ok=True)

STORAGE_STATE = CONFIG_DIR / "storage_state.json"
