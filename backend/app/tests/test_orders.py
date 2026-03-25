from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_current_user
from app.api.v1.orders import get_order_service, router
from app.db.models.order import OrderStatus
from app.db.models.user import UserRole
from app.db.session import get_db_session


class FakeOrderService:
    async def list_orders(self, *, session, actor, status_filter, limit, offset):
        return [
            SimpleNamespace(
                id=uuid4(),
                listing_id=uuid4(),
                buyer_id=actor.id,
                farmer_id=uuid4(),
                agreed_price=2550.0,
                quantity=20.0,
                status=OrderStatus.pending,
                payment_id=None,
                created_at=datetime.now(timezone.utc),
            )
        ]

    async def get_order_by_id(self, *, session, actor, order_id):
        return SimpleNamespace(
            id=order_id,
            listing_id=uuid4(),
            buyer_id=actor.id,
            farmer_id=uuid4(),
            agreed_price=2550.0,
            quantity=20.0,
            status=OrderStatus.accepted,
            payment_id=None,
            created_at=datetime.now(timezone.utc),
        )


class FakePaymentService:
    async def create_payment_intent(self, *, order):
        return {
            "provider": "razorpay",
            "payment_order_id": "order_mock_123",
            "amount_paise": 5100000,
            "currency": "INR",
            "key_id": "rzp_test_placeholder",
            "status": "mock-created",
        }


def _build_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    async def fake_db():
        yield None

    async def fake_current_user():
        return SimpleNamespace(id=uuid4(), role=UserRole.buyer)

    app.dependency_overrides[get_db_session] = fake_db
    app.dependency_overrides[get_current_user] = fake_current_user
    app.dependency_overrides[get_order_service] = lambda: FakeOrderService()
    from app.api.v1.orders import get_payment_service

    app.dependency_overrides[get_payment_service] = lambda: FakePaymentService()
    return app


def test_orders_endpoint_returns_current_user_orders() -> None:
    client = TestClient(_build_app())
    response = client.get("/orders/")
    assert response.status_code == 200
    payload = response.json()
    assert payload[0]["status"] == "pending"


def test_payment_intent_endpoint_returns_mock_order() -> None:
    client = TestClient(_build_app())
    response = client.post(f"/orders/{uuid4()}/payment-intent")
    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "razorpay"
    assert payload["status"] == "mock-created"
