from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.db.models.user import UserRole


class VerifyOtpRequest(BaseModel):
    phone: str = Field(..., examples=["+919876543210"])
    role: UserRole = Field(..., examples=["farmer"])
    name: str | None = Field(default=None, examples=["Suresh Patil"])
    otp: str | None = Field(default=None, examples=["123456"])
    firebase_id_token: str | None = Field(
        default=None,
        description="Firebase ID token from client SDK (used when OTP_PROVIDER=firebase).",
    )


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int


class UserSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    phone: str
    role: UserRole
    name: str | None
    location_lat: float | None
    location_long: float | None
    farm_size: float | None
    created_at: datetime


class VerifyOtpResponse(BaseModel):
    token: AuthTokenResponse
    user: UserSummary
