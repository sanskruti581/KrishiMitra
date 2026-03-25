from datetime import date

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import DbSession, require_roles
from app.db.models.user import User, UserRole
from app.schemas.price import (
    CurrentPriceSummaryResponse,
    LatestPriceSnapshotResponse,
    PriceIngestionRequest,
    PriceIngestionResponse,
    PriceResponse,
    PriceTrendPointResponse,
)
from app.services.price_service import PriceService

router = APIRouter(prefix="/prices", tags=["prices"])


def get_price_service() -> PriceService:
    return PriceService()


@router.post(
    "/ingest",
    response_model=PriceIngestionResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Ingest market price rows",
)
async def ingest_prices(
    payload: PriceIngestionRequest,
    session: DbSession,
    _: User = Depends(require_roles(UserRole.admin)),
    service: PriceService = Depends(get_price_service),
) -> PriceIngestionResponse:
    processed = await service.ingest_prices(session=session, rows=payload.rows)
    return PriceIngestionResponse(processed=processed)


@router.get(
    "/",
    response_model=list[PriceResponse],
    status_code=status.HTTP_200_OK,
    summary="List market prices with filters",
)
async def list_prices(
    session: DbSession,
    crop: str | None = Query(default=None),
    district: str | None = Query(default=None),
    state: str | None = Query(default=None),
    mandi_name: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    service: PriceService = Depends(get_price_service),
) -> list[PriceResponse]:
    prices = await service.list_prices(
        session=session,
        crop=crop,
        district=district,
        state=state,
        mandi_name=mandi_name,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )
    return [PriceResponse.model_validate(item) for item in prices]


@router.get(
    "/latest",
    response_model=list[LatestPriceSnapshotResponse],
    status_code=status.HTTP_200_OK,
    summary="Get latest mandi price snapshots",
)
async def latest_prices(
    session: DbSession,
    crop: str | None = Query(default=None),
    district: str | None = Query(default=None),
    state: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    service: PriceService = Depends(get_price_service),
) -> list[LatestPriceSnapshotResponse]:
    snapshots = await service.latest_snapshots(
        session=session,
        crop=crop,
        district=district,
        state=state,
        limit=limit,
    )
    return [LatestPriceSnapshotResponse.model_validate(item) for item in snapshots]


@router.get(
    "/current",
    response_model=list[CurrentPriceSummaryResponse],
    status_code=status.HTTP_200_OK,
    summary="Get current price summaries grouped by crop and district",
)
async def current_price_summary(
    session: DbSession,
    crop: str | None = Query(default=None),
    district: str | None = Query(default=None),
    state: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    service: PriceService = Depends(get_price_service),
) -> list[CurrentPriceSummaryResponse]:
    summaries = await service.get_current_price_summary(
        session=session,
        crop=crop,
        district=district,
        state=state,
        limit=limit,
    )
    return [CurrentPriceSummaryResponse.model_validate(item) for item in summaries]


@router.get(
    "/trends",
    response_model=list[PriceTrendPointResponse],
    status_code=status.HTTP_200_OK,
    summary="Get average daily price trends",
)
async def price_trends(
    session: DbSession,
    crop: str | None = Query(default=None),
    district: str | None = Query(default=None),
    state: str | None = Query(default=None),
    days: int = Query(default=30, ge=1, le=180),
    service: PriceService = Depends(get_price_service),
) -> list[PriceTrendPointResponse]:
    trends = await service.get_price_trends(
        session=session,
        crop=crop,
        district=district,
        state=state,
        days=days,
    )
    return [PriceTrendPointResponse.model_validate(item) for item in trends]
