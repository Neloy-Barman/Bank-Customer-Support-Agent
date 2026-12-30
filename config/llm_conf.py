import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

LLM_API_KEY = os.environ["OPENAI_API_KEY"]
LLM_BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = os.environ["LLM_MODEL"]
LLM_TEMPERATURE = float(os.environ.get("LLM_TEMPERATURE", "0.2"))

FALLBACK_LLM_API_KEY = os.environ["FALLBACK_LLM_API_KEY"]
FALLBACK_LLM_BASE_URL = os.environ.get(
    "FALLBACK_LLM_BASE_URL", "https://api.openai.com/v1"
)
FALLBACK_LLM_MODEL = os.environ["FALLBACK_LLM_MODEL"]
