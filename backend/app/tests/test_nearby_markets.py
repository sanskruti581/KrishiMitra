from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.nearby_markets import get_maps_service, get_nearby_market_service, router
from app.db.session import get_db_session


class FakeNearbyMarketService:
    async def list_nearby_markets(self, **kwargs):
        return [
            {
                "state": "Maharashtra",
                "district": "Ahilyanagar",
                "mandi_name": "Rahuri",
                "crop": "Onion",
                "date": date(2026, 3, 24),
                "min_price": 2200.0,
                "max_price": 2600.0,
                "modal_price": 2400.0,
                "arrival_qty": 100.0,
                "source": "test",
                "distance_km": 0.0,
            }
        ]


class FakeMapsService:
    def build_market_map_context(self, *, district: str):
        return {
            "district": district,
            "google_maps_search_url": "https://maps.test/search",
            "static_map_url": None,
        }


def _build_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    async def fake_db():
        yield None

    app.dependency_overrides[get_db_session] = fake_db
    app.dependency_overrides[get_nearby_market_service] = lambda: FakeNearbyMarketService()
    app.dependency_overrides[get_maps_service] = lambda: FakeMapsService()
    return app


def test_nearby_markets_map_context_endpoint_returns_urls() -> None:
    client = TestClient(_build_app())
    response = client.get("/nearby-markets/map-context?district=Ahilyanagar")
    assert response.status_code == 200
    assert response.json()["google_maps_search_url"] == "https://maps.test/search"
