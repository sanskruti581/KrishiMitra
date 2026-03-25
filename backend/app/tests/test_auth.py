from __future__ import annotations

import asyncio
import importlib

from app.services import auth_service


def test_mock_otp_verifier_accepts_default_mock_code() -> None:
    module = importlib.reload(auth_service)
    result = asyncio.run(
        module.OtpVerifier().verify(
            phone="+919876543210",
            otp="123456",
            firebase_id_token=None,
        )
    )
    assert result.is_verified is True


def test_mock_otp_verifier_rejects_wrong_code() -> None:
    module = importlib.reload(auth_service)
    result = asyncio.run(
        module.OtpVerifier().verify(
            phone="+919876543210",
            otp="000000",
            firebase_id_token=None,
        )
    )
    assert result.is_verified is False
