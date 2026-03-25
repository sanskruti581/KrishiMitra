from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.db.models.user import UserRole


class UserMeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    phone: str
    role: UserRole
    name: str | None
    location_lat: float | None
    location_long: float | None
    farm_size: float | None
    created_at: datetime
    updated_at: datetime


class UserMeUpdateRequest(BaseModel):
    name: str | None = Field(default=None, examples=["Suresh Patil"])
    location_lat: float | None = Field(default=None, examples=[19.0948])
    location_long: float | None = Field(default=None, examples=[74.7480])
    farm_size: float | None = Field(default=None, examples=[2.5], description="Farm size in acres.")
    aadhaar_hash: str | None = Field(
        default=None,
        description="Hashed Aadhaar identifier for trust; never store raw Aadhaar.",
    )
