from pydantic import BaseModel, Field


class ConversationState(BaseModel):
    user_input: str | None = None
    verified: bool = False
    verification_retry_count: int = 3
    prompt_injection: bool = False
    # stage: list = ["ACC_QUERY"]
    stage: str | None = None
