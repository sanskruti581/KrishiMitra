from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.db.models.crop_listing import ListingStatus, QualityGrade, QuantityUnit


class ListingCreateRequest(BaseModel):
    crop_name: str = Field(..., examples=["Onion"])
    district: str | None = Field(default=None, examples=["Ahilyanagar"])
    variety: str | None = Field(default=None, examples=["N-53"])
    quantity: float = Field(..., gt=0, examples=[2000])
    unit: QuantityUnit = Field(default=QuantityUnit.kg)
    quality_grade: QualityGrade = Field(default=QualityGrade.a)
    expected_price: float = Field(..., gt=0, examples=[2500])
    location_lat: float | None = Field(default=None, examples=[19.0948])
    location_long: float | None = Field(default=None, examples=[74.7480])
    harvest_date: date | None = None
    description: str | None = Field(default=None, max_length=1000)


class ListingUpdateRequest(BaseModel):
    crop_name: str | None = None
    district: str | None = None
    variety: str | None = None
    quantity: float | None = Field(default=None, gt=0)
    unit: QuantityUnit | None = None
    quality_grade: QualityGrade | None = None
    expected_price: float | None = Field(default=None, gt=0)
    location_lat: float | None = None
    location_long: float | None = None
    harvest_date: date | None = None
    description: str | None = Field(default=None, max_length=1000)
    status: ListingStatus | None = None


class ListingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    farmer_id: UUID
    crop_name: str
    district: str | None
    variety: str | None
    quantity: float
    unit: QuantityUnit
    quality_grade: QualityGrade
    expected_price: float
    photos_urls: list[str]
    location_lat: float | None
    location_long: float | None
    status: ListingStatus
    harvest_date: date | None
    description: str | None
    created_at: datetime


class ListingSearchParams(BaseModel):
    crop: str | None = None
    district: str | None = None
    min_price: float | None = Field(default=None, ge=0)
    max_price: float | None = Field(default=None, ge=0)
    lat: float | None = None
    long: float | None = None
    radius_km: float | None = Field(default=None, gt=0)
    status: ListingStatus = ListingStatus.active
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @field_validator("max_price")
    @classmethod
    def validate_price_range(cls, max_price: float | None, info):
        min_price = info.data.get("min_price")
        if min_price is not None and max_price is not None and max_price < min_price:
            raise ValueError("max_price must be greater than or equal to min_price")
        return max_price
