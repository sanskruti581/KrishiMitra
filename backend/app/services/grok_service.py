from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from app.core.config import get_settings
from app.ml.infer import ForecastPoint, SellRecommendation
from app.schemas.chat import GrokChatRequest
from app.services.prediction_service import PredictionService
from app.services.price_service import PriceService


@dataclass
class GrokChatResult:
    answer: str
    model: str
    provider: str
    used_tools: list[str]
    context_summary: dict[str, str | float | int | None]


class GrokService:
    def __init__(
        self,
        price_service: PriceService | None = None,
        prediction_service: PredictionService | None = None,
    ) -> None:
        self.settings = get_settings()
        self.price_service = price_service or PriceService()
        self.prediction_service = prediction_service or PredictionService(price_service=self.price_service)

    async def answer(
        self,
        *,
        session,
        payload: GrokChatRequest,
    ) -> GrokChatResult:
        context, used_tools = await self._build_context(session=session, payload=payload)
        if self.settings.grok_api_key and "your_" not in self.settings.grok_api_key.lower():
            try:
                answer = await self._call_grok_api(payload=payload, context=context)
                return GrokChatResult(
                    answer=answer,
                    model=self.settings.grok_model,
                    provider="xai",
                    used_tools=used_tools,
                    context_summary=context,
                )
            except httpx.HTTPError:
                pass

        answer = self._build_fallback_answer(payload=payload, context=context)
        return GrokChatResult(
            answer=answer,
            model=self.settings.grok_model,
            provider="fallback",
            used_tools=used_tools,
            context_summary=context,
        )

    async def _build_context(self, *, session, payload: GrokChatRequest) -> tuple[dict[str, str | float | int | None], list[str]]:
        context: dict[str, str | float | int | None] = {
            "crop": payload.crop,
            "district": payload.district,
            "language": payload.language,
            "image_count": len(payload.image_urls),
        }
        used_tools: list[str] = []

        if payload.crop and payload.district:
            latest = await self.price_service.latest_snapshots(
                session=session,
                crop=payload.crop,
                district=payload.district,
                limit=3,
            )
            if latest:
                modal_prices = [item.modal_price for item in latest]
                context["latest_modal_price_avg"] = round(sum(modal_prices) / len(modal_prices), 2)
                context["latest_market_count"] = len(latest)
                context["latest_price_date"] = str(max(item.date for item in latest))
                used_tools.append("prices")

            prediction = await self.prediction_service.get_or_generate_prediction(
                session=session,
                crop=payload.crop,
                district=payload.district,
                horizon_days=5,
            )
            context["best_sell_date"] = str(prediction.best_time_to_sell.best_sell_date)
            context["best_sell_price"] = prediction.best_time_to_sell.expected_modal_price
            used_tools.append("prediction")

        if payload.image_urls:
            context["image_analysis"] = "Image URLs provided; visual quality analysis requires multimodal provider support."
            used_tools.append("image-analysis")

        return context, used_tools

    async def _call_grok_api(self, *, payload: GrokChatRequest, context: dict[str, str | float | int | None]) -> str:
        system_prompt = (
            "You are KrushiMitra AI, a calm farmer-friendly market advisor for Maharashtra. "
            "Reply in simple Marathi first when possible, and mix Hindi or English only when helpful. "
            "Keep the response practical, short, and action-oriented. Mention mandi prices, likely sell timing, "
            "and risk factors when context is available."
        )
        user_prompt = (
            f"Farmer question: {payload.message}\n"
            f"Context: {context}\n"
            "Answer in a supportive, farmer-friendly tone with clear next steps."
        )

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.settings.grok_base_url.rstrip('/')}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.settings.grok_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.settings.grok_model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.3,
                },
            )
            response.raise_for_status()
            body = response.json()

        return body["choices"][0]["message"]["content"].strip()

    @staticmethod
    def _build_fallback_answer(
        *,
        payload: GrokChatRequest,
        context: dict[str, str | float | int | None],
    ) -> str:
        crop = context.get("crop") or "crop"
        district = context.get("district") or "your district"
        latest_price = context.get("latest_modal_price_avg")
        best_sell_date = context.get("best_sell_date")
        best_sell_price = context.get("best_sell_price")

        lines = [
            f"{crop} बाबत {district} साठी सल्ला:",
        ]
        if latest_price is not None:
            lines.append(f"सध्याचा सरासरी modal rate साधारण {latest_price} आहे.")
        if best_sell_date and best_sell_price:
            lines.append(f"अंदाजानुसार {best_sell_date} जवळ विक्री केल्यास भाव {best_sell_price} पर्यंत जाऊ शकतो.")
        lines.append("तुमच्या मालाची गुणवत्ता, साठवण क्षमता, आणि वाहतूक खर्च पाहून निर्णय घ्या.")
        lines.append(f"तुमचा प्रश्न: {payload.message}")
        return " ".join(lines)
