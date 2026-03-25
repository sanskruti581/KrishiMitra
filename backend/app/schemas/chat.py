from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ChatMessageCreateRequest(BaseModel):
    receiver_id: UUID
    message: str = Field(..., min_length=1, max_length=2000)
    message_type: str = Field(default="text", max_length=30)


class ChatMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    sender_id: UUID
    receiver_id: UUID | None
    message: str
    message_type: str
    created_at: datetime


class ConversationSummaryResponse(BaseModel):
    other_user_id: UUID
    last_message: str
    last_message_type: str
    last_message_at: datetime
    sent_by_me: bool


class GrokChatRequest(BaseModel):
    message: str = Field(..., min_length=2, max_length=4000)
    crop: str | None = None
    district: str | None = None
    language: str | None = Field(default="mr")
    image_urls: list[str] = Field(default_factory=list, max_length=3)


class GrokChatResponse(BaseModel):
    answer: str
    model: str
    provider: str
    used_tools: list[str]
    context_summary: dict[str, str | float | int | None] = Field(default_factory=dict)
