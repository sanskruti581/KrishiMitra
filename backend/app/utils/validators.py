from __future__ import annotations

import re


PHONE_PATTERN = re.compile(r"^\+[1-9]\d{9,14}$")


def normalize_phone_number(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if not digits:
        raise ValueError("Phone number is required")

    if len(digits) == 10:
        normalized = f"+91{digits}"
    else:
        normalized = f"+{digits}"

    if not PHONE_PATTERN.match(normalized):
        raise ValueError("Phone number must be in E.164-compatible format")
    return normalized


def validate_coordinate_pair(lat: float | None, long: float | None) -> None:
    if (lat is None) != (long is None):
        raise ValueError("Both latitude and longitude must be provided together")
    if lat is None or long is None:
        return
    if not -90 <= lat <= 90:
        raise ValueError("Latitude must be between -90 and 90")
    if not -180 <= long <= 180:
        raise ValueError("Longitude must be between -180 and 180")
