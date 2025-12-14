from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=1,
        description="User message sent to the chatbot",
    )


class ChatResponse(BaseModel):
    prompt: str
    response: str
