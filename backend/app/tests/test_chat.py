from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_current_user
from app.api.v1.chat import get_chat_service, router
from app.db.models.user import UserRole
from app.db.session import get_db_session


class FakeChatService:
    async def list_conversations(self, *, session, current_user, limit: int):
        return [
            {
                "other_user_id": uuid4(),
                "last_message": "Need 20 quintals",
                "last_message_type": "text",
                "last_message_at": datetime.now(timezone.utc),
                "sent_by_me": False,
            }
        ]


def _build_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    async def fake_db():
        yield None

    async def fake_current_user():
        return SimpleNamespace(id=uuid4(), role=UserRole.buyer)

    app.dependency_overrides[get_db_session] = fake_db
    app.dependency_overrides[get_current_user] = fake_current_user
    app.dependency_overrides[get_chat_service] = lambda: FakeChatService()
    return app


def test_chat_conversations_endpoint_returns_payload() -> None:
    client = TestClient(_build_app())
    response = client.get("/chat/conversations?limit=5")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["last_message"] == "Need 20 quintals"
