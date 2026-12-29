from pydantic import BaseModel, Field


class HumanHandoffResponse(BaseModel):
    reason: str = Field(
        description="Why the conversation is being handed off to a human agent."
    )
    language: str = Field(
        description="Detected language of the conversation."
    )
    summary: str = Field(
        description="Short summary of the conversation for the human agent."
    )
