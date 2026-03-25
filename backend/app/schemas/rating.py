from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RatingCreateRequest(BaseModel):
    order_id: UUID
    score: int = Field(..., ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1000)


class RatingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    order_id: UUID
    reviewer_id: UUID
    reviewee_id: UUID
    score: int
    comment: str | None
    role_context: str | None
    created_at: datetime


class RatingSummaryResponse(BaseModel):
    user_id: UUID
    average_score: float
    total_ratings: int
