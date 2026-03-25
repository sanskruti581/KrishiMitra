from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_current_user
from app.api.v1.prices import get_price_service, router
from app.db.models.user import UserRole
from app.db.session import get_db_session


class FakePriceService:
    async def ingest_prices(self, *, session, rows):
        return len(rows)

    async def list_prices(self, **kwargs):
        return [
            SimpleNamespace(
                id=uuid4(),
                date=date(2026, 3, 24),
                state="Maharashtra",
                district="Ahilyanagar",
                mandi_name="Rahuri",
                crop="Onion",
                min_price=2200.0,
                max_price=2600.0,
                modal_price=2400.0,
                arrival_qty=120.0,
                source="manual-test",
            )
        ]

    async def latest_snapshots(self, **kwargs):
        return await self.list_prices()

    async def get_current_price_summary(self, **kwargs):
        return [
            {
                "crop": "Onion",
                "district": "Ahilyanagar",
                "state": "Maharashtra",
                "latest_date": date(2026, 3, 24),
                "market_count": 3,
                "avg_modal_price": 2410.0,
                "min_modal_price": 2280.0,
                "max_modal_price": 2550.0,
            }
        ]

    async def get_price_trends(self, **kwargs):
        return [
            {
                "date": date(2026, 3, 20),
                "avg_modal_price": 2300.0,
                "min_modal_price": 2200.0,
                "max_modal_price": 2400.0,
                "observations": 4,
            }
        ]


def _build_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    async def fake_db():
        yield None

    async def fake_current_user():
        return SimpleNamespace(id=uuid4(), role=UserRole.admin)

    app.dependency_overrides[get_db_session] = fake_db
    app.dependency_overrides[get_current_user] = fake_current_user
    app.dependency_overrides[get_price_service] = lambda: FakePriceService()
    return app


def test_prices_endpoint_returns_filtered_rows() -> None:
    client = TestClient(_build_app())
    response = client.get("/prices/?crop=Onion")
    assert response.status_code == 200
    payload = response.json()
    assert payload[0]["mandi_name"] == "Rahuri"


def test_price_trends_endpoint_returns_series() -> None:
    client = TestClient(_build_app())
    response = client.get("/prices/trends?crop=Onion&district=Ahilyanagar")
    assert response.status_code == 200
    payload = response.json()
    assert payload[0]["observations"] == 4


def test_current_prices_endpoint_returns_summary() -> None:
    client = TestClient(_build_app())
    response = client.get("/prices/current?crop=Onion")
    assert response.status_code == 200
    payload = response.json()
    assert payload[0]["market_count"] == 3
    assert payload[0]["avg_modal_price"] == 2410.0


def test_price_ingest_endpoint_returns_processed_count() -> None:
    client = TestClient(_build_app())
    response = client.post(
        "/prices/ingest",
        json={
            "rows": [
                {
                    "date": "2026-03-24",
                    "state": "Maharashtra",
                    "district": "Ahilyanagar",
                    "mandi_name": "Rahuri",
                    "crop": "Onion",
                    "min_price": 2200,
                    "max_price": 2600,
                    "modal_price": 2400,
                    "arrival_qty": 120,
                    "source": "test-feed",
                }
            ]
        },
    )
    assert response.status_code == 202
    assert response.json()["processed"] == 1
