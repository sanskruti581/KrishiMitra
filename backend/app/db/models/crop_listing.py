import enum
import uuid
from datetime import date, datetime

from geoalchemy2 import Geometry
from sqlalchemy import Date, DateTime, Enum, Float, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class QuantityUnit(str, enum.Enum):
    kg = "kg"
    quintal = "quintal"
    ton = "ton"


class QualityGrade(str, enum.Enum):
    a = "A"
    b = "B"
    c = "C"


class ListingStatus(str, enum.Enum):
    active = "active"
    negotiated = "negotiated"
    sold = "sold"
    cancelled = "cancelled"


class CropListing(Base):
    __tablename__ = "crop_listings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    farmer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    crop_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    district: Mapped[str | None] = mapped_column(String(100), index=True)
    variety: Mapped[str | None] = mapped_column(String(120))
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[QuantityUnit] = mapped_column(Enum(QuantityUnit, name="quantity_unit"), nullable=False)
    quality_grade: Mapped[QualityGrade] = mapped_column(
        Enum(QualityGrade, name="quality_grade"),
        nullable=False,
        index=True,
    )
    expected_price: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    photos_urls: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False, default=list)
    location_lat: Mapped[float | None] = mapped_column(Float)
    location_long: Mapped[float | None] = mapped_column(Float)
    location_geom: Mapped[str | None] = mapped_column(Geometry("POINT", srid=4326, spatial_index=True))
    status: Mapped[ListingStatus] = mapped_column(
        Enum(ListingStatus, name="listing_status"),
        nullable=False,
        default=ListingStatus.active,
        index=True,
    )
    harvest_date: Mapped[date | None] = mapped_column(Date)
    description: Mapped[str | None] = mapped_column(String(1000))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
