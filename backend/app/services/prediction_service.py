from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from fastapi import HTTPException, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.prediction import Prediction
from app.ml.infer import (
    ForecastPoint,
    SellRecommendation,
    build_sell_recommendation,
    forecast_price_window,
)
from app.ml.loader import ArtifactLoader
from app.services.price_service import PriceService


@dataclass
class PredictionEnvelope:
    prediction: Prediction
    source: str
    history_points_used: int
    latest_observed_date: date
    latest_observed_modal_price: float
    forecast_window: list[ForecastPoint]
    best_time_to_sell: SellRecommendation


class PredictionService:
    def __init__(
        self,
        price_service: PriceService | None = None,
        artifact_loader: ArtifactLoader | None = None,
    ) -> None:
        self.price_service = price_service or PriceService()
        self.artifact_loader = artifact_loader or ArtifactLoader()

    async def list_predictions(
        self,
        *,
        session: AsyncSession,
        crop: str | None = None,
        district: str | None = None,
        limit: int = 20,
    ) -> list[Prediction]:
        query = select(Prediction)
        filters: list[object] = []
        if crop:
            filters.append(Prediction.crop.ilike(f"%{crop.strip()}%"))
        if district:
            filters.append(Prediction.district.ilike(f"%{district.strip()}%"))
        if filters:
            query = query.where(and_(*filters))
        query = query.order_by(Prediction.predicted_for_date.desc(), Prediction.created_at.desc()).limit(limit)
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_or_generate_prediction(
        self,
        *,
        session: AsyncSession,
        crop: str,
        district: str,
        predicted_for_date: date | None = None,
        horizon_days: int = 7,
    ) -> PredictionEnvelope:
        target_date = predicted_for_date or (date.today() + timedelta(days=1))

        historical_prices = await self.price_service.get_historical_prices(
            session=session,
            crop=crop,
            district=district,
            limit=30,
        )
        if not historical_prices:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No historical prices found for the requested crop and district",
            )

        history_points_used = min(len(historical_prices), 7)
        latest_observed = historical_prices[-1]
        artifact = self.artifact_loader.load_metadata()

        forecast_window = forecast_price_window(
            [row.modal_price for row in historical_prices],
            start_date=target_date,
            horizon_days=horizon_days,
            model_version=artifact.model_version,
        )
        best_time_to_sell = build_sell_recommendation(latest_observed.modal_price, forecast_window)

        predictions_by_date = await self._upsert_prediction_window(
            session=session,
            crop=crop.strip(),
            district=district.strip(),
            forecast_window=forecast_window,
            model_version=artifact.model_version,
        )
        prediction = predictions_by_date[target_date]

        return PredictionEnvelope(
            prediction=prediction,
            source="historical-fallback",
            history_points_used=history_points_used,
            latest_observed_date=latest_observed.date,
            latest_observed_modal_price=latest_observed.modal_price,
            forecast_window=forecast_window,
            best_time_to_sell=best_time_to_sell,
        )

    async def _upsert_prediction_window(
        self,
        *,
        session: AsyncSession,
        crop: str,
        district: str,
        forecast_window: list[ForecastPoint],
        model_version: str,
    ) -> dict[date, Prediction]:
        requested_dates = [point.predicted_for_date for point in forecast_window]
        existing_result = await session.execute(
            select(Prediction).where(
                and_(
                    Prediction.crop.ilike(crop),
                    Prediction.district.ilike(district),
                    Prediction.predicted_for_date.in_(requested_dates),
                )
            )
        )
        existing_predictions = {
            item.predicted_for_date: item
            for item in existing_result.scalars().all()
        }

        for point in forecast_window:
            prediction = existing_predictions.get(point.predicted_for_date)
            if prediction is None:
                prediction = Prediction(
                    crop=crop,
                    district=district,
                    predicted_for_date=point.predicted_for_date,
                    predicted_modal_price=point.predicted_modal_price,
                    confidence_score=point.confidence_score,
                    model_version=model_version,
                )
                session.add(prediction)
                existing_predictions[point.predicted_for_date] = prediction
                continue

            prediction.predicted_modal_price = point.predicted_modal_price
            prediction.confidence_score = point.confidence_score
            prediction.model_version = model_version

        await session.commit()
        return existing_predictions
