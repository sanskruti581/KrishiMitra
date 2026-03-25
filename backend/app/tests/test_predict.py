from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.predict import get_prediction_service, router
from app.db.session import get_db_session
from app.ml.infer import build_sell_recommendation, forecast_price_window, infer_price_from_history


class FakePredictionService:
    async def get_or_generate_prediction(self, *, session, crop: str, district: str, predicted_for_date, horizon_days):
        forecast_window = [
            {
                "predicted_for_date": date(2026, 3, 25),
                "predicted_modal_price": 2430.0,
                "confidence_score": 0.81,
            },
            {
                "predicted_for_date": date(2026, 3, 26),
                "predicted_modal_price": 2490.0,
                "confidence_score": 0.78,
            },
        ]
        prediction = SimpleNamespace(
            id=uuid4(),
            crop=crop,
            district=district,
            predicted_for_date=predicted_for_date or date(2026, 3, 25),
            predicted_modal_price=2430.0,
            confidence_score=0.81,
            model_version="historical-fallback-v1",
        )
        best_time_to_sell = {
            "best_sell_date": date(2026, 3, 26),
            "expected_modal_price": 2490.0,
            "expected_gain_vs_latest": 140.0,
            "hold_days": 1,
            "recommendation": "Hold briefly if storage quality is good.",
        }
        return SimpleNamespace(
            prediction=prediction,
            source="historical-fallback",
            history_points_used=7,
            latest_observed_date=date(2026, 3, 24),
            latest_observed_modal_price=2350.0,
            forecast_window=forecast_window,
            best_time_to_sell=best_time_to_sell,
        )


def _build_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    async def fake_db():
        yield None

    app.dependency_overrides[get_db_session] = fake_db
    app.dependency_overrides[get_prediction_service] = lambda: FakePredictionService()
    return app


def test_infer_price_from_history_returns_positive_prediction() -> None:
    result = infer_price_from_history([2100, 2200, 2300, 2400], predicted_for_date=date.today())
    assert result.predicted_modal_price > 0
    assert 0.35 <= result.confidence_score <= 0.93


def test_forecast_window_and_sell_recommendation_are_generated() -> None:
    forecast = forecast_price_window(
        [2100, 2200, 2300, 2400, 2450, 2500],
        start_date=date.today(),
        horizon_days=5,
    )
    recommendation = build_sell_recommendation(2500, forecast)
    assert len(forecast) == 5
    assert recommendation.best_sell_date >= forecast[0].predicted_for_date
    assert isinstance(recommendation.recommendation, str)


def test_predict_endpoint_uses_service_result() -> None:
    client = TestClient(_build_app())
    response = client.post("/predict/", json={"crop": "Onion", "district": "Ahilyanagar", "horizon_days": 7})
    assert response.status_code == 200
    payload = response.json()
    assert payload["crop"] == "Onion"
    assert payload["source"] == "historical-fallback"
    assert payload["best_time_to_sell"]["expected_modal_price"] == 2490.0
    assert len(payload["forecast_window"]) == 2
