from enum import Enum
from pydantic import BaseModel, Field


class Intent(str, Enum):
    RAG = "RAG"
    ACC_QUERY = "ACC_QUERY"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class Language(str, Enum):
    BANGLA = "Bangla"
    ENGLISH = "English"
    BANGLISH = "Banglish"


class IntentClassification(BaseModel):
    intent: Intent = Field(description="Classified intent of the user's message.")
    language: Language = Field(description="Detected language of the user's message.")
