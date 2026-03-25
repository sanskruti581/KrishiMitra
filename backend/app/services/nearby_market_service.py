from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.market import NearbyMarketResponse
from app.services.price_service import PriceService
from app.utils.geo import get_district_centroid, haversine_km, normalize_district_name
from app.utils.validators import validate_coordinate_pair


class NearbyMarketService:
    def __init__(self, price_service: PriceService | None = None) -> None:
        self.price_service = price_service or PriceService()

    async def list_nearby_markets(
        self,
        *,
        session: AsyncSession,
        district: str | None = None,
        lat: float | None = None,
        long: float | None = None,
        crop: str | None = None,
        limit: int = 10,
    ) -> list[NearbyMarketResponse]:
        try:
            validate_coordinate_pair(lat, long)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        if lat is not None and long is not None:
            origin = (lat, long)
        else:
            origin = get_district_centroid(district)

        snapshots = await self.price_service.latest_snapshots(
            session=session,
            crop=crop,
            limit=max(limit * 5, 25),
        )

        requested_district = normalize_district_name(district)
        markets: list[NearbyMarketResponse] = []
        for snapshot in snapshots:
            normalized_market_district = normalize_district_name(snapshot.district)
            if requested_district and requested_district == normalized_market_district:
                distance_km = 0.0
            elif origin is not None:
                market_centroid = get_district_centroid(snapshot.district)
                if market_centroid is None:
                    distance_km = None
                else:
                    distance_km = round(
                        haversine_km(origin[0], origin[1], market_centroid[0], market_centroid[1]),
                        2,
                    )
            else:
                distance_km = None

            markets.append(
                NearbyMarketResponse(
                    state=snapshot.state,
                    district=snapshot.district,
                    mandi_name=snapshot.mandi_name,
                    crop=snapshot.crop,
                    date=snapshot.date,
                    min_price=snapshot.min_price,
                    max_price=snapshot.max_price,
                    modal_price=snapshot.modal_price,
                    arrival_qty=snapshot.arrival_qty,
                    source=snapshot.source,
                    distance_km=distance_km,
                )
            )

        markets.sort(
            key=lambda item: (
                item.distance_km is None,
                item.distance_km if item.distance_km is not None else float("inf"),
                -item.date.toordinal(),
                -item.modal_price,
            )
        )
        return markets[:limit]
