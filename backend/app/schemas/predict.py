from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PricePredictionRequest(BaseModel):
    crop: str = Field(..., min_length=2, examples=["Onion"])
    district: str = Field(..., min_length=2, examples=["Ahilyanagar"])
    predicted_for_date: date | None = Field(default=None)
    horizon_days: int = Field(default=7, ge=1, le=14)


class StoredPredictionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    crop: str
    district: str
    predicted_for_date: date
    predicted_modal_price: float
    confidence_score: float | None
    model_version: str | None
    created_at: datetime


class PricePredictionResponse(BaseModel):
    crop: str
    district: str
    predicted_for_date: date
    predicted_modal_price: float
    confidence_score: float | None
    model_version: str | None
    source: str
    history_points_used: int
    latest_observed_date: date
    latest_observed_modal_price: float
    forecast_window: list["ForecastPointResponse"]
    best_time_to_sell: "BestTimeToSellResponse"


class ForecastPointResponse(BaseModel):
    predicted_for_date: date
    predicted_modal_price: float
    confidence_score: float


class BestTimeToSellResponse(BaseModel):
    best_sell_date: date
    expected_modal_price: float
    expected_gain_vs_latest: float
    hold_days: int
    recommendation: str
