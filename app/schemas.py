"""
app/schemas.py
--------------
Pydantic models for request validation and response serialization.
Used by FastAPI to auto-validate incoming JSON and auto-document the API.
"""

from pydantic import BaseModel, Field


class SummarizeRequest(BaseModel):
    """
    Request body for POST /summarize
    """
    dialogue: str = Field(
        ...,
        min_length=10,
        description="The multi-turn dialogue text to summarize.",
        example=(
            "Alice: Are you coming to the meeting?\n"
            "Bob: Yes, I'll be there at 3pm.\n"
            "Alice: Great, see you then!"
        ),
    )


class SummarizeResponse(BaseModel):
    """
    Response body for POST /summarize
    """
    summary: str = Field(
        ...,
        description="The generated summary of the input dialogue.",
    )
    dialogue: str = Field(
        ...,
        description="The original dialogue echoed back for reference.",
    )


class HealthResponse(BaseModel):
    """
    Response body for GET /health
    """
    status: str = Field(default="ok")
    model:  str = Field(default="t5-fine-tuned-samsum")
    device: str = Field(description="cpu or cuda")