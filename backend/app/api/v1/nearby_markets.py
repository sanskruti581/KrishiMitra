from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import DbSession
from app.schemas.maps import MapContextResponse
from app.schemas.market import NearbyMarketResponse
from app.services.maps_service import MapsService
from app.services.nearby_market_service import NearbyMarketService

router = APIRouter(prefix="/nearby-markets", tags=["nearby-markets"])


def get_nearby_market_service() -> NearbyMarketService:
    return NearbyMarketService()


def get_maps_service() -> MapsService:
    return MapsService()


@router.get(
    "/",
    response_model=list[NearbyMarketResponse],
    status_code=status.HTTP_200_OK,
    summary="Get nearby mandi snapshots based on district or coordinates",
)
async def get_nearby_markets(
    session: DbSession,
    district: str | None = Query(default=None),
    lat: float | None = Query(default=None),
    long: float | None = Query(default=None),
    crop: str | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
    service: NearbyMarketService = Depends(get_nearby_market_service),
) -> list[NearbyMarketResponse]:
    if district is None and (lat is None or long is None):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide either a district or both lat and long",
        )
    return await service.list_nearby_markets(
        session=session,
        district=district,
        lat=lat,
        long=long,
        crop=crop,
        limit=limit,
    )


@router.get(
    "/map-context",
    response_model=MapContextResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Google Maps context for a district mandi search",
)
async def get_map_context(
    district: str = Query(..., min_length=2),
    service: MapsService = Depends(get_maps_service),
) -> MapContextResponse:
    return service.build_market_map_context(district=district)
