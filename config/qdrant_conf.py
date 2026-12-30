import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.environ["QDRANT_PORT"])
QDRANT_COLLECTION = os.environ["QDRANT_COLLECTION"]
