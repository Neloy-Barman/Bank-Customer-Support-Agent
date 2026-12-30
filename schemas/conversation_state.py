from typing import List, Dict
from contextvars import ContextVar
from pydantic import BaseModel, Field


class ConversationState(BaseModel):
    # user_input: str | None = None
    # pending_query: str | None = None
    verified: bool = False
    verification_retry_count: int = 3
    prompt_injection: bool = False
    language: str | None = None
    # stage: list = ["ACC_QUERY"]
    stage: str | None = None
    conversation_buffer: list[dict] = Field(default_factory=list)
    prompt_injection_attempt_buffer: list[str] = []


session_state: ContextVar[ConversationState] = ContextVar(
    "session_state",
    default=ConversationState(),
)
