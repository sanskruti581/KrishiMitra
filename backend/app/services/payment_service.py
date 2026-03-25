from __future__ import annotations

import base64
import uuid

import httpx

from app.core.config import get_settings
from app.db.models.order import Order
from app.schemas.order import PaymentIntentResponse


class PaymentService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def create_payment_intent(self, *, order: Order) -> PaymentIntentResponse:
        amount_paise = int(round(order.agreed_price * order.quantity * 100))
        key_id = self.settings.razorpay_key_id
        key_secret = self.settings.razorpay_key_secret

        if not key_id or not key_secret or "placeholder" in key_id.lower():
            return PaymentIntentResponse(
                provider="razorpay",
                payment_order_id=f"order_mock_{uuid.uuid4().hex[:12]}",
                amount_paise=amount_paise,
                key_id=key_id,
                status="mock-created",
            )

        auth_token = base64.b64encode(f"{key_id}:{key_secret}".encode("utf-8")).decode("utf-8")
        payload = {
            "amount": amount_paise,
            "currency": "INR",
            "receipt": f"krushi-{order.id}",
            "notes": {
                "order_id": str(order.id),
                "listing_id": str(order.listing_id),
                "buyer_id": str(order.buyer_id),
            },
        }

        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                "https://api.razorpay.com/v1/orders",
                headers={"Authorization": f"Basic {auth_token}"},
                json=payload,
            )
            response.raise_for_status()
            body = response.json()

        return PaymentIntentResponse(
            provider="razorpay",
            payment_order_id=body["id"],
            amount_paise=int(body["amount"]),
            currency=body.get("currency", "INR"),
            key_id=key_id,
            status=body.get("status", "created"),
        )
