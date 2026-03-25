from __future__ import annotations

from math import asin, cos, radians, sin, sqrt


DISTRICT_CENTROIDS: dict[str, tuple[float, float]] = {
    "ahilyanagar": (19.0948, 74.7480),
    "ahmednagar": (19.0948, 74.7480),
    "amravati": (20.9374, 77.7796),
    "aurangabad": (19.8762, 75.3433),
    "chhatrapati sambhajinagar": (19.8762, 75.3433),
    "jalgaon": (21.0077, 75.5626),
    "kolhapur": (16.7050, 74.2433),
    "nagpur": (21.1458, 79.0882),
    "nashik": (19.9975, 73.7898),
    "pune": (18.5204, 73.8567),
    "satara": (17.6805, 74.0183),
    "solapur": (17.6599, 75.9064),
}


def normalize_district_name(district: str | None) -> str | None:
    if not district:
        return None
    return " ".join(district.strip().lower().split())


def get_district_centroid(district: str | None) -> tuple[float, float] | None:
    normalized = normalize_district_name(district)
    if not normalized:
        return None
    return DISTRICT_CENTROIDS.get(normalized)


def haversine_km(lat1: float, long1: float, lat2: float, long2: float) -> float:
    lat1_rad = radians(lat1)
    long1_rad = radians(long1)
    lat2_rad = radians(lat2)
    long2_rad = radians(long2)

    dlat = lat2_rad - lat1_rad
    dlong = long2_rad - long1_rad
    hav = sin(dlat / 2) ** 2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlong / 2) ** 2
    return 6371.0 * 2 * asin(sqrt(hav))
