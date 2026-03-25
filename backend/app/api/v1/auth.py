from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import DbSession
from app.core.config import get_settings
from app.schemas.auth import AuthTokenResponse, VerifyOtpRequest, VerifyOtpResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service() -> AuthService:
    # Avoid FastAPI inspecting AuthService __init__ params for OpenAPI schema.
    return AuthService()


@router.post(
    "/verify-otp",
    response_model=VerifyOtpResponse,
    status_code=status.HTTP_200_OK,
    summary="Verify OTP and login/register user",
)
async def verify_otp(
    payload: VerifyOtpRequest,
    session: DbSession,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> VerifyOtpResponse:
    token, user = await auth_service.verify_otp_and_issue_token(
        session=session,
        phone=payload.phone,
        role=payload.role,
        name=payload.name,
        otp=payload.otp,
        firebase_id_token=payload.firebase_id_token,
    )
    settings = get_settings()
    return VerifyOtpResponse(
        token=AuthTokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in_minutes=settings.jwt_access_token_expire_minutes,
        ),
        user=user,
    )
