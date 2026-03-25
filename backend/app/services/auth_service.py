from __future__ import annotations

import pathlib
from dataclasses import dataclass

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import create_access_token
from app.db.models.user import User, UserRole
from app.utils.validators import normalize_phone_number

settings = get_settings()


@dataclass
class OtpVerificationResult:
    phone: str
    is_verified: bool


class OtpVerifier:
    """OTP verification abstraction with pluggable providers."""

    async def verify(
        self,
        *,
        phone: str,
        otp: str | None,
        firebase_id_token: str | None,
    ) -> OtpVerificationResult:
        provider = settings.otp_provider.lower()
        if provider == "mock":
            if otp != settings.mock_otp:
                return OtpVerificationResult(phone=phone, is_verified=False)
            return OtpVerificationResult(phone=phone, is_verified=True)

        if provider == "firebase":
            return await self._verify_with_firebase(phone=phone, firebase_id_token=firebase_id_token)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unsupported OTP provider configured: {settings.otp_provider}",
        )

    async def _verify_with_firebase(
        self, *, phone: str, firebase_id_token: str | None
    ) -> OtpVerificationResult:
        if not firebase_id_token:
            return OtpVerificationResult(phone=phone, is_verified=False)
        try:
            import firebase_admin
            from firebase_admin import auth, credentials

            if not firebase_admin._apps:
                cred_path = settings.firebase_service_account_json_path
                if not cred_path or not pathlib.Path(cred_path).exists():
                    raise ValueError("Firebase service account JSON path is missing or invalid.")
                firebase_admin.initialize_app(credentials.Certificate(cred_path))

            decoded = auth.verify_id_token(firebase_id_token)
            token_phone = decoded.get("phone_number")
            if token_phone != phone:
                return OtpVerificationResult(phone=phone, is_verified=False)
            return OtpVerificationResult(phone=phone, is_verified=True)
        except Exception:
            return OtpVerificationResult(phone=phone, is_verified=False)


class AuthService:
    def __init__(self, otp_verifier: OtpVerifier | None = None):
        self.otp_verifier = otp_verifier or OtpVerifier()

    async def verify_otp_and_issue_token(
        self,
        *,
        session: AsyncSession,
        phone: str,
        role: UserRole,
        name: str | None,
        otp: str | None,
        firebase_id_token: str | None,
    ) -> tuple[str, User]:
        try:
            normalized_phone = normalize_phone_number(phone)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
        verification = await self.otp_verifier.verify(
            phone=normalized_phone,
            otp=otp,
            firebase_id_token=firebase_id_token,
        )
        if not verification.is_verified:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="OTP verification failed")

        user = await self._upsert_user(session=session, phone=normalized_phone, role=role, name=name)
        token = create_access_token(
            subject=str(user.id),
            extra_claims={"phone": user.phone, "role": user.role.value},
        )
        return token, user

    async def _upsert_user(
        self, *, session: AsyncSession, phone: str, role: UserRole, name: str | None
    ) -> User:
        result = await session.execute(select(User).where(User.phone == phone))
        user = result.scalar_one_or_none()

        if user is None:
            user = User(phone=phone, role=role, name=name)
            session.add(user)
        else:
            user.role = role
            if name:
                user.name = name

        await session.commit()
        await session.refresh(user)
        return user
