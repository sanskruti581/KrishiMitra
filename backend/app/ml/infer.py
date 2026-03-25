from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from math import pi, sin
import statistics


@dataclass
class InferenceResult:
    predicted_modal_price: float
    confidence_score: float
    model_version: str
    source: str
    history_points_used: int


@dataclass
class ForecastPoint:
    predicted_for_date: date
    predicted_modal_price: float
    confidence_score: float


@dataclass
class SellRecommendation:
    best_sell_date: date
    expected_modal_price: float
    expected_gain_vs_latest: float
    hold_days: int
    recommendation: str


def forecast_price_window(
    historical_prices: list[float],
    *,
    start_date: date,
    horizon_days: int,
    model_version: str = "historical-fallback-v1",
) -> list[ForecastPoint]:
    if not historical_prices:
        raise ValueError("At least one historical price is required for inference")

    recent = historical_prices[-7:]
    weights = list(range(1, len(recent) + 1))
    weighted_average = sum(price * weight for price, weight in zip(recent, weights, strict=False)) / sum(weights)
    latest_price = recent[-1]

    if len(recent) > 1:
        trend_per_step = (recent[-1] - recent[0]) / (len(recent) - 1)
        volatility = statistics.pstdev(recent) / max(weighted_average, 1.0)
    else:
        trend_per_step = 0.0
        volatility = 0.0

    base_confidence = max(0.4, min(0.93, 0.92 - volatility))
    mean_reversion = (weighted_average - latest_price) * 0.2
    seasonality_amplitude = min(abs(trend_per_step) * 0.6, weighted_average * 0.012)

    forecast: list[ForecastPoint] = []
    for offset in range(horizon_days):
        current_date = date.fromordinal(start_date.toordinal() + offset)
        damping = 0.92**offset
        directional_adjustment = trend_per_step * (offset + 1) * damping
        seasonal_adjustment = seasonality_amplitude * sin(((offset + 1) / max(horizon_days, 2)) * pi)
        projected_price = weighted_average + mean_reversion + directional_adjustment + seasonal_adjustment
        confidence_score = max(0.35, min(0.93, base_confidence - (offset * 0.03)))
        forecast.append(
            ForecastPoint(
                predicted_for_date=current_date,
                predicted_modal_price=round(max(projected_price, 0.0), 2),
                confidence_score=round(confidence_score, 2),
            )
        )

    return forecast


def build_sell_recommendation(
    latest_observed_modal_price: float,
    forecast_window: list[ForecastPoint],
) -> SellRecommendation:
    if not forecast_window:
        raise ValueError("forecast_window must contain at least one point")

    best_point = max(forecast_window, key=lambda item: item.predicted_modal_price)
    expected_gain = round(best_point.predicted_modal_price - latest_observed_modal_price, 2)
    hold_days = max((best_point.predicted_for_date - date.today()).days, 0)
    meaningful_move = max(50.0, latest_observed_modal_price * 0.03)

    if expected_gain >= meaningful_move:
        recommendation = (
            f"Hold for about {hold_days} day(s) if storage quality is good. "
            f"The forecast peaks near {best_point.predicted_modal_price:.0f}."
        )
    elif expected_gain <= -meaningful_move:
        recommendation = (
            "The next few days look softer than the latest mandi price. "
            "Selling soon is safer unless you expect a local demand spike."
        )
    else:
        recommendation = (
            "The forecast window looks fairly stable. "
            "Sell based on logistics, crop quality, and transport convenience."
        )

    return SellRecommendation(
        best_sell_date=best_point.predicted_for_date,
        expected_modal_price=best_point.predicted_modal_price,
        expected_gain_vs_latest=expected_gain,
        hold_days=hold_days,
        recommendation=recommendation,
    )


def infer_price_from_history(
    historical_prices: list[float],
    *,
    predicted_for_date: date,
    model_version: str = "historical-fallback-v1",
) -> InferenceResult:
    point = forecast_price_window(
        historical_prices,
        start_date=predicted_for_date,
        horizon_days=1,
        model_version=model_version,
    )[0]

    return InferenceResult(
        predicted_modal_price=point.predicted_modal_price,
        confidence_score=point.confidence_score,
        model_version=model_version,
        source="historical-fallback",
        history_points_used=min(len(historical_prices), 7),
    )
