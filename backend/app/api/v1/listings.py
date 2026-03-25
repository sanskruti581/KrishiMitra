from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status

from app.api.deps import DbSession, get_current_user
from app.db.models.user import User
from app.schemas.listing import (
    ListingCreateRequest,
    ListingResponse,
    ListingSearchParams,
    ListingUpdateRequest,
)
from app.services.listing_service import ListingService
from app.utils.validators import validate_coordinate_pair

router = APIRouter(prefix="/listings", tags=["listings"])


def get_listing_service() -> ListingService:
    # Avoid FastAPI inspecting ListingService __init__ kwargs for OpenAPI.
    return ListingService()


@router.post(
    "/",
    response_model=ListingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create crop listing with multiple photos",
)
async def create_listing(
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    crop_name: str = Form(...),
    district: str | None = Form(default=None),
    variety: str | None = Form(default=None),
    quantity: float = Form(...),
    unit: str = Form("kg"),
    quality_grade: str = Form("A"),
    expected_price: float = Form(...),
    location_lat: float | None = Form(default=None),
    location_long: float | None = Form(default=None),
    harvest_date: str | None = Form(default=None),
    description: str | None = Form(default=None),
    photos: list[UploadFile] = File(default_factory=list),
    service: ListingService = Depends(get_listing_service),
) -> ListingResponse:
    payload = ListingCreateRequest(
        crop_name=crop_name,
        district=district,
        variety=variety,
        quantity=quantity,
        unit=unit,
        quality_grade=quality_grade,
        expected_price=expected_price,
        location_lat=location_lat,
        location_long=location_long,
        harvest_date=harvest_date,
        description=description,
    )
    listing = await service.create_listing(
        session=session,
        farmer=current_user,
        payload=payload,
        image_files=photos,
    )
    return ListingResponse.model_validate(listing)


@router.get(
    "/",
    response_model=list[ListingResponse],
    status_code=status.HTTP_200_OK,
    summary="Search crop listings by crop, district, price, and radius",
)
async def search_listings(
    session: DbSession,
    crop: str | None = Query(default=None),
    district: str | None = Query(default=None),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    lat: float | None = Query(default=None),
    long: float | None = Query(default=None),
    radius_km: float | None = Query(default=None, gt=0),
    status_filter: str = Query(default="active", alias="status"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: ListingService = Depends(get_listing_service),
) -> list[ListingResponse]:
    if lat is not None or long is not None or radius_km is not None:
        try:
            validate_coordinate_pair(lat, long)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
        if radius_km is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="radius_km is required when filtering by coordinates",
            )

    params = ListingSearchParams(
        crop=crop,
        district=district,
        min_price=min_price,
        max_price=max_price,
        lat=lat,
        long=long,
        radius_km=radius_km,
        status=status_filter,
        limit=limit,
        offset=offset,
    )
    listings = await service.search_listings(session=session, params=params)
    return [ListingResponse.model_validate(item) for item in listings]


@router.get(
    "/{listing_id}",
    response_model=ListingResponse,
    status_code=status.HTTP_200_OK,
    summary="Get listing details by id",
)
async def get_listing_by_id(
    listing_id: UUID,
    session: DbSession,
    service: ListingService = Depends(get_listing_service),
) -> ListingResponse:
    listing = await service.get_listing_by_id(session=session, listing_id=listing_id)
    return ListingResponse.model_validate(listing)


@router.put(
    "/{listing_id}",
    response_model=ListingResponse,
    status_code=status.HTTP_200_OK,
    summary="Update listing",
)
async def update_listing(
    listing_id: UUID,
    payload: ListingUpdateRequest,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ListingService = Depends(get_listing_service),
) -> ListingResponse:
    listing = await service.get_listing_by_id(session=session, listing_id=listing_id)
    listing = await service.update_listing(
        session=session,
        listing=listing,
        actor=current_user,
        payload=payload,
    )
    return ListingResponse.model_validate(listing)


@router.delete(
    "/{listing_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete listing",
)
async def delete_listing(
    listing_id: UUID,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ListingService = Depends(get_listing_service),
) -> None:
    listing = await service.get_listing_by_id(session=session, listing_id=listing_id)
    await service.delete_listing(session=session, listing=listing, actor=current_user)


@router.patch(
    "/{listing_id}/media",
    response_model=ListingResponse,
    status_code=status.HTTP_200_OK,
    summary="Replace listing photos",
)
async def replace_listing_media(
    listing_id: UUID,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    photos: list[UploadFile] = File(...),
    service: ListingService = Depends(get_listing_service),
) -> ListingResponse:
    listing = await service.get_listing_by_id(session=session, listing_id=listing_id)
    listing = await service.update_listing(
        session=session,
        listing=listing,
        actor=current_user,
        payload=ListingUpdateRequest(),
        image_files=photos,
    )
    return ListingResponse.model_validate(listing)
