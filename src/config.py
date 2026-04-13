from dotenv import load_dotenv
import os

load_dotenv()

HEADLESS = os.getenv("HEADLESS", "true") == "true"
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output/")
