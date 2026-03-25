from fastapi import APIRouter, Depends, Query, status

from app.api.deps import DbSession
from app.schemas.predict import PricePredictionRequest, PricePredictionResponse, StoredPredictionResponse
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/predict", tags=["predict"])


def get_prediction_service() -> PredictionService:
    return PredictionService()


@router.post(
    "/",
    response_model=PricePredictionResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate or fetch a price prediction",
)
async def generate_prediction(
    payload: PricePredictionRequest,
    session: DbSession,
    service: PredictionService = Depends(get_prediction_service),
) -> PricePredictionResponse:
    result = await service.get_or_generate_prediction(
        session=session,
        crop=payload.crop,
        district=payload.district,
        predicted_for_date=payload.predicted_for_date,
        horizon_days=payload.horizon_days,
    )
    return PricePredictionResponse(
        crop=result.prediction.crop,
        district=result.prediction.district,
        predicted_for_date=result.prediction.predicted_for_date,
        predicted_modal_price=result.prediction.predicted_modal_price,
        confidence_score=result.prediction.confidence_score,
        model_version=result.prediction.model_version,
        source=result.source,
        history_points_used=result.history_points_used,
        latest_observed_date=result.latest_observed_date,
        latest_observed_modal_price=result.latest_observed_modal_price,
        forecast_window=result.forecast_window,
        best_time_to_sell=result.best_time_to_sell,
    )


@router.get(
    "/",
    response_model=list[StoredPredictionResponse],
    status_code=status.HTTP_200_OK,
    summary="List stored predictions",
)
async def list_predictions(
    session: DbSession,
    crop: str | None = Query(default=None),
    district: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    service: PredictionService = Depends(get_prediction_service),
) -> list[StoredPredictionResponse]:
    predictions = await service.list_predictions(
        session=session,
        crop=crop,
        district=district,
        limit=limit,
    )
    return [StoredPredictionResponse.model_validate(item) for item in predictions]
