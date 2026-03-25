from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.api.deps import get_current_user, require_roles
from app.api.v1.users import get_user_service, router
from app.db.models.user import UserRole
from app.db.session import get_db_session


class FakeUserService:
    async def update_me(self, *, session, user, payload):
        return SimpleNamespace(
            id=user.id,
            phone=user.phone,
            role=user.role,
            name=payload.name or user.name,
            location_lat=payload.location_lat,
            location_long=payload.location_long,
            farm_size=payload.farm_size,
            created_at=user.created_at,
            updated_at=datetime.now(timezone.utc),
        )


def _build_user_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    async def fake_db():
        yield None

    async def fake_current_user():
        now = datetime.now(timezone.utc)
        return SimpleNamespace(
            id=uuid4(),
            phone="+919876543210",
            role=UserRole.farmer,
            name="Suresh Patil",
            location_lat=19.09,
            location_long=74.74,
            farm_size=2.5,
            created_at=now,
            updated_at=now,
        )

    app.dependency_overrides[get_db_session] = fake_db
    app.dependency_overrides[get_current_user] = fake_current_user
    app.dependency_overrides[get_user_service] = lambda: FakeUserService()
    return app


def test_get_me_returns_current_user_profile() -> None:
    client = TestClient(_build_user_app())
    response = client.get("/users/me")
    assert response.status_code == 200
    payload = response.json()
    assert payload["phone"] == "+919876543210"
    assert payload["role"] == "farmer"


def test_update_me_returns_updated_profile() -> None:
    client = TestClient(_build_user_app())
    response = client.put(
        "/users/me",
        json={
            "name": "Updated Farmer",
            "location_lat": 18.52,
            "location_long": 73.85,
            "farm_size": 3.0,
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["name"] == "Updated Farmer"
    assert payload["farm_size"] == 3.0


def test_require_roles_allows_matching_role() -> None:
    app = FastAPI()

    async def fake_current_user():
        return SimpleNamespace(id=uuid4(), role=UserRole.admin)

    @app.get("/admin")
    async def protected_route(_: SimpleNamespace = Depends(require_roles(UserRole.admin))):
        return {"status": "ok"}

    app.dependency_overrides[get_current_user] = fake_current_user
    client = TestClient(app)
    response = client.get("/admin")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_require_roles_rejects_non_matching_role() -> None:
    app = FastAPI()

    async def fake_current_user():
        return SimpleNamespace(id=uuid4(), role=UserRole.buyer)

    @app.get("/admin")
    async def protected_route(_: SimpleNamespace = Depends(require_roles(UserRole.admin))):
        return {"status": "ok"}

    app.dependency_overrides[get_current_user] = fake_current_user
    client = TestClient(app)
    response = client.get("/admin")
    assert response.status_code == 403
