from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PriceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    date: date
    state: str
    district: str
    mandi_name: str
    crop: str
    min_price: float
    max_price: float
    modal_price: float
    arrival_qty: float | None
    source: str | None


@dataclass
class PriceTrendPoint:
    date: date
    avg_modal_price: float
    min_modal_price: float
    max_modal_price: float
    observations: int


class PriceTrendPointResponse(BaseModel):
    date: date
    avg_modal_price: float
    min_modal_price: float
    max_modal_price: float
    observations: int


class LatestPriceSnapshotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    date: date
    state: str
    district: str
    mandi_name: str
    crop: str
    min_price: float
    max_price: float
    modal_price: float
    arrival_qty: float | None
    source: str | None


class PriceIngestionRow(BaseModel):
    date: date
    state: str = Field(..., min_length=2)
    district: str = Field(..., min_length=2)
    mandi_name: str = Field(..., min_length=2)
    crop: str = Field(..., min_length=2)
    min_price: float = Field(..., ge=0)
    max_price: float = Field(..., ge=0)
    modal_price: float = Field(..., ge=0)
    arrival_qty: float | None = Field(default=None, ge=0)
    source: str | None = None


class PriceIngestionRequest(BaseModel):
    rows: list[PriceIngestionRow] = Field(..., min_length=1)


class PriceIngestionResponse(BaseModel):
    processed: int


@dataclass
class CurrentPriceSummary:
    crop: str
    district: str
    state: str
    latest_date: date
    market_count: int
    avg_modal_price: float
    min_modal_price: float
    max_modal_price: float


class CurrentPriceSummaryResponse(BaseModel):
    crop: str
    district: str
    state: str
    latest_date: date
    market_count: int
    avg_modal_price: float
    min_modal_price: float
    max_modal_price: float
