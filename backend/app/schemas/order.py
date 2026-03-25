from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.db.models.order import OrderStatus


class OrderCreateRequest(BaseModel):
    listing_id: UUID
    quantity: float = Field(..., gt=0)
    agreed_price: float = Field(..., gt=0)


class OrderStatusUpdateRequest(BaseModel):
    status: OrderStatus
    payment_id: str | None = Field(default=None, max_length=150)


class PaymentIntentResponse(BaseModel):
    provider: str
    payment_order_id: str
    amount_paise: int
    currency: str = "INR"
    key_id: str | None = None
    status: str


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    listing_id: UUID
    buyer_id: UUID
    farmer_id: UUID
    agreed_price: float
    quantity: float
    status: OrderStatus
    payment_id: str | None
    created_at: datetime
