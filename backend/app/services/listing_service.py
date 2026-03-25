from __future__ import annotations

import uuid

from fastapi import HTTPException, UploadFile, status
from geoalchemy2 import WKTElement
from sqlalchemy import Select, and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.crop_listing import CropListing, ListingStatus
from app.db.models.user import User, UserRole
from app.schemas.listing import ListingCreateRequest, ListingSearchParams, ListingUpdateRequest
from app.services.storage_service import StorageService
from app.utils.validators import validate_coordinate_pair


class ListingService:
    def __init__(self, storage_service: StorageService | None = None):
        self.storage_service = storage_service or StorageService()

    async def create_listing(
        self,
        *,
        session: AsyncSession,
        farmer: User,
        payload: ListingCreateRequest,
        image_files: list[UploadFile],
    ) -> CropListing:
        if farmer.role != UserRole.farmer:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only farmers can create listings")
        try:
            validate_coordinate_pair(payload.location_lat, payload.location_long)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        listing = CropListing(
            farmer_id=farmer.id,
            crop_name=payload.crop_name,
            district=payload.district,
            variety=payload.variety,
            quantity=payload.quantity,
            unit=payload.unit,
            quality_grade=payload.quality_grade,
            expected_price=payload.expected_price,
            photos_urls=[],
            location_lat=payload.location_lat,
            location_long=payload.location_long,
            status=ListingStatus.active,
            harvest_date=payload.harvest_date,
            description=payload.description,
        )
        if payload.location_lat is not None and payload.location_long is not None:
            listing.location_geom = WKTElement(
                f"POINT({payload.location_long} {payload.location_lat})", srid=4326
            )

        session.add(listing)
        await session.flush()

        image_urls = await self.storage_service.save_listing_images(str(listing.id), image_files)
        listing.photos_urls = image_urls

        await session.commit()
        await session.refresh(listing)
        return listing

    async def get_listing_by_id(self, *, session: AsyncSession, listing_id: uuid.UUID) -> CropListing:
        result = await session.execute(select(CropListing).where(CropListing.id == listing_id))
        listing = result.scalar_one_or_none()
        if listing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found")
        return listing

    async def search_listings(self, *, session: AsyncSession, params: ListingSearchParams) -> list[CropListing]:
        query: Select[tuple[CropListing]] = select(CropListing)
        filters = [CropListing.status == params.status]

        if params.crop:
            filters.append(CropListing.crop_name.ilike(f"%{params.crop}%"))
        if params.district:
            filters.append(CropListing.district.ilike(f"%{params.district}%"))
        if params.min_price is not None:
            filters.append(CropListing.expected_price >= params.min_price)
        if params.max_price is not None:
            filters.append(CropListing.expected_price <= params.max_price)

        if params.lat is not None and params.long is not None and params.radius_km is not None:
            search_point = func.ST_SetSRID(func.ST_MakePoint(params.long, params.lat), 4326)
            filters.append(
                func.ST_DWithin(
                    func.Geography(CropListing.location_geom),
                    func.Geography(search_point),
                    params.radius_km * 1000,
                )
            )

        query = (
            query.where(and_(*filters))
            .order_by(CropListing.created_at.desc())
            .limit(params.limit)
            .offset(params.offset)
        )
        result = await session.execute(query)
        return list(result.scalars().all())

    async def update_listing(
        self,
        *,
        session: AsyncSession,
        listing: CropListing,
        actor: User,
        payload: ListingUpdateRequest,
        image_files: list[UploadFile] | None = None,
    ) -> CropListing:
        if actor.role != UserRole.admin and listing.farmer_id != actor.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to update this listing")

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(listing, field, value)
        try:
            validate_coordinate_pair(listing.location_lat, listing.location_long)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        if listing.location_lat is not None and listing.location_long is not None:
            listing.location_geom = WKTElement(
                f"POINT({listing.location_long} {listing.location_lat})",
                srid=4326,
            )

        if image_files:
            old_images = listing.photos_urls or []
            new_images = await self.storage_service.save_listing_images(str(listing.id), image_files)
            listing.photos_urls = new_images if new_images else old_images
            if new_images:
                await self.storage_service.delete_listing_images(old_images)

        await session.commit()
        await session.refresh(listing)
        return listing

    async def delete_listing(self, *, session: AsyncSession, listing: CropListing, actor: User) -> None:
        if actor.role != UserRole.admin and listing.farmer_id != actor.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to delete this listing")

        if listing.photos_urls:
            await self.storage_service.delete_listing_images(listing.photos_urls)

        await session.delete(listing)
        await session.commit()
