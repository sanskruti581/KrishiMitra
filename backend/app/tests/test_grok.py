from __future__ import annotations

from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_current_user
from app.api.v1.chat import get_grok_service, router
from app.db.models.user import UserRole
from app.db.session import get_db_session


class FakeGrokService:
    async def answer(self, *, session, payload):
        return SimpleNamespace(
            answer="कांदा साठी दोन दिवस थांबणे फायदेशीर दिसते.",
            model="grok-test",
            provider="fallback",
            used_tools=["prices", "prediction"],
            context_summary={"best_sell_price": 2550.0},
        )


def _build_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    async def fake_db():
        yield None

    async def fake_current_user():
        return SimpleNamespace(id=uuid4(), role=UserRole.farmer)

    app.dependency_overrides[get_db_session] = fake_db
    app.dependency_overrides[get_current_user] = fake_current_user
    app.dependency_overrides[get_grok_service] = lambda: FakeGrokService()
    return app


def test_grok_endpoint_returns_farmer_friendly_answer() -> None:
    client = TestClient(_build_app())
    response = client.post(
        "/chat/grok",
        json={"message": "कांद्याचा भाव कधी वाढेल?", "crop": "Onion", "district": "Ahilyanagar"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert "थांबणे" in payload["answer"]
    assert payload["used_tools"] == ["prices", "prediction"]
