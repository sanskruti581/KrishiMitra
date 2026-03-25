from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_current_user
from app.api.v1.ratings import get_rating_service, router
from app.db.models.user import UserRole
from app.db.session import get_db_session


class FakeRatingService:
    async def create_rating(self, *, session, actor, payload):
        return SimpleNamespace(
            id=uuid4(),
            order_id=payload.order_id,
            reviewer_id=actor.id,
            reviewee_id=uuid4(),
            score=payload.score,
            comment=payload.comment,
            role_context="buyer_to_farmer",
            created_at=datetime.now(timezone.utc),
        )

    async def list_ratings_for_user(self, *, session, user_id):
        return [
            SimpleNamespace(
                id=uuid4(),
                order_id=uuid4(),
                reviewer_id=uuid4(),
                reviewee_id=user_id,
                score=5,
                comment="Reliable trade",
                role_context="buyer_to_farmer",
                created_at=datetime.now(timezone.utc),
            )
        ]

    async def get_rating_summary(self, *, session, user_id):
        return {
            "user_id": user_id,
            "average_score": 4.8,
            "total_ratings": 6,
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
    app.dependency_overrides[get_rating_service] = lambda: FakeRatingService()
    return app


def test_create_rating_returns_created_rating() -> None:
    client = TestClient(_build_app())
    response = client.post("/ratings/", json={"order_id": str(uuid4()), "score": 5, "comment": "Very good"})
    assert response.status_code == 201
    assert response.json()["score"] == 5


def test_rating_summary_returns_average() -> None:
    client = TestClient(_build_app())
    response = client.get(f"/ratings/user/{uuid4()}/summary")
    assert response.status_code == 200
    assert response.json()["average_score"] == 4.8
