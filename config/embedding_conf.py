import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

EMBEDDING_API_KEY = os.environ["OPENAI_API_KEY"]
EMBEDDING_BASE_URL = os.environ.get(
    "OPENAI_BASE_URL", "https://api.openai.com/v1"
)
EMBEDDING_MODEL = os.environ["EMBEDDING_MODEL"]
