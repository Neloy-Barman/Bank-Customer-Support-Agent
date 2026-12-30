import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

PROMPTGUARD_API_KEY = os.environ["PROMPTGUARD_API_KEY"]
PROMPTGUARD_SCAN_URL = "https://api.promptguard.co/api/v1/security/scan"
