from __future__ import annotations

import asyncio
from datetime import date, datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
from pydantic import ValidationError

from app.api.deps import get_current_user
from app.api.v1.listings import get_listing_service, router
from app.db.models.crop_listing import ListingStatus, QualityGrade, QuantityUnit
from app.db.models.user import UserRole
from app.db.session import get_db_session
from app.schemas.listing import ListingSearchParams
from app.services.storage_service import StorageService


class FakeUploadFile:
    def __init__(self, filename: str, content: bytes) -> None:
        self.filename = filename
        self._content = content

    async def read(self) -> bytes:
        return self._content

    async def close(self) -> None:
        return None


def _build_listing(
    *,
    listing_id=None,
    farmer_id=None,
    crop_name: str = "Onion",
    district: str = "Ahilyanagar",
) -> SimpleNamespace:
    now = datetime.now(timezone.utc)
    return SimpleNamespace(
        id=listing_id or uuid4(),
        farmer_id=farmer_id or uuid4(),
        crop_name=crop_name,
        district=district,
        variety="N-53",
        quantity=1200.0,
        unit=QuantityUnit.kg,
        quality_grade=QualityGrade.a,
        expected_price=2450.0,
        photos_urls=["/media/listings/demo-1.jpg"],
        location_lat=19.09,
        location_long=74.74,
        status=ListingStatus.active,
        harvest_date=date(2026, 3, 20),
        description="Fresh onion lot",
        created_at=now,
    )


class FakeListingService:
    def __init__(self) -> None:
        self._listing = _build_listing()

    async def search_listings(self, *, session, params):
        return [self._listing]

    async def get_listing_by_id(self, *, session, listing_id):
        self._listing.id = listing_id
        return self._listing

    async def update_listing(self, *, session, listing, actor, payload, image_files=None):
        if image_files:
            listing.photos_urls = [f"/media/listings/{photo.filename}" for photo in image_files]
        return listing


def _build_listing_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)
    service = FakeListingService()

    async def fake_db():
        yield None

    async def fake_current_user():
        return SimpleNamespace(id=service._listing.farmer_id, role=UserRole.farmer)

    app.dependency_overrides[get_db_session] = fake_db
    app.dependency_overrides[get_current_user] = fake_current_user
    app.dependency_overrides[get_listing_service] = lambda: service
    return app


def test_listing_search_params_reject_invalid_price_range() -> None:
    with pytest.raises(ValidationError):
        ListingSearchParams(min_price=1000, max_price=900)


def test_storage_service_saves_and_deletes_listing_images(tmp_path: Path) -> None:
    media_root = tmp_path / "media"
    service = StorageService(media_root=str(media_root))
    upload = FakeUploadFile("tomato.png", b"binary-image")

    urls = asyncio.run(service.save_listing_images("listing-1", [upload]))
    assert len(urls) == 1

    stored_file = media_root / "listings" / "listing-1"
    assert any(stored_file.iterdir())

    asyncio.run(service.delete_listing_images(urls))
    assert list(stored_file.iterdir()) == []


def test_listing_search_requires_full_geo_filter_triplet() -> None:
    client = TestClient(_build_listing_app())
    response = client.get("/listings/?lat=19.09&long=74.74")
    assert response.status_code == 400
    assert "radius_km" in response.json()["detail"]


def test_replace_listing_media_returns_updated_listing() -> None:
    client = TestClient(_build_listing_app())
    response = client.patch(
        f"/listings/{uuid4()}/media",
        files=[("photos", ("fresh-onion.jpg", b"image-bytes", "image/jpeg"))],
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["photos_urls"] == ["/media/listings/fresh-onion.jpg"]
