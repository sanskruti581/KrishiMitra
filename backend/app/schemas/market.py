from __future__ import annotations

from datetime import date

from pydantic import BaseModel


class NearbyMarketResponse(BaseModel):
    state: str
    district: str
    mandi_name: str
    crop: str
    date: date
    min_price: float
    max_price: float
    modal_price: float
    arrival_qty: float | None
    source: str | None
    distance_km: float | None
