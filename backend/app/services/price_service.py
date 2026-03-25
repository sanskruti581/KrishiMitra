from __future__ import annotations

from datetime import date

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.jobs.price_ingestion import ingest_market_prices
from app.db.models.market_price import MarketPrice
from app.schemas.price import CurrentPriceSummary, PriceIngestionRow, PriceTrendPoint


class PriceService:
    async def ingest_prices(self, *, session: AsyncSession, rows: list[PriceIngestionRow]) -> int:
        payload = [row.model_dump() for row in rows]
        return await ingest_market_prices(session, payload)

    async def list_prices(
        self,
        *,
        session: AsyncSession,
        crop: str | None = None,
        district: str | None = None,
        state: str | None = None,
        mandi_name: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[MarketPrice]:
        query = select(MarketPrice)
        filters = self._build_filters(
            crop=crop,
            district=district,
            state=state,
            mandi_name=mandi_name,
            start_date=start_date,
            end_date=end_date,
        )
        if filters:
            query = query.where(and_(*filters))
        query = query.order_by(MarketPrice.date.desc(), MarketPrice.modal_price.desc()).limit(limit).offset(offset)
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_current_price_summary(
        self,
        *,
        session: AsyncSession,
        crop: str | None = None,
        district: str | None = None,
        state: str | None = None,
        limit: int = 20,
    ) -> list[CurrentPriceSummary]:
        snapshots = await self.latest_snapshots(
            session=session,
            crop=crop,
            district=district,
            state=state,
            limit=max(limit * 10, 50),
        )

        grouped: dict[tuple[str, str, str, date], list[MarketPrice]] = {}
        for item in snapshots:
            key = (item.crop, item.district, item.state, item.date)
            grouped.setdefault(key, []).append(item)

        summaries = [
            CurrentPriceSummary(
                crop=group_crop,
                district=group_district,
                state=group_state,
                latest_date=group_date,
                market_count=len(rows),
                avg_modal_price=round(sum(row.modal_price for row in rows) / len(rows), 2),
                min_modal_price=min(row.modal_price for row in rows),
                max_modal_price=max(row.modal_price for row in rows),
            )
            for (group_crop, group_district, group_state, group_date), rows in grouped.items()
        ]
        summaries.sort(key=lambda item: (item.latest_date, item.avg_modal_price), reverse=True)
        return summaries[:limit]

    async def latest_snapshots(
        self,
        *,
        session: AsyncSession,
        crop: str | None = None,
        district: str | None = None,
        state: str | None = None,
        limit: int = 20,
    ) -> list[MarketPrice]:
        subquery = select(
            MarketPrice.district.label("district"),
            MarketPrice.mandi_name.label("mandi_name"),
            MarketPrice.crop.label("crop"),
            func.max(MarketPrice.date).label("latest_date"),
        )
        filters = self._build_filters(crop=crop, district=district, state=state)
        if filters:
            subquery = subquery.where(and_(*filters))

        subquery = subquery.group_by(
            MarketPrice.district,
            MarketPrice.mandi_name,
            MarketPrice.crop,
        ).subquery()

        query = (
            select(MarketPrice)
            .join(
                subquery,
                and_(
                    MarketPrice.district == subquery.c.district,
                    MarketPrice.mandi_name == subquery.c.mandi_name,
                    MarketPrice.crop == subquery.c.crop,
                    MarketPrice.date == subquery.c.latest_date,
                ),
            )
            .order_by(MarketPrice.date.desc(), MarketPrice.modal_price.desc(), MarketPrice.mandi_name.asc())
            .limit(limit)
        )
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_price_trends(
        self,
        *,
        session: AsyncSession,
        crop: str | None = None,
        district: str | None = None,
        state: str | None = None,
        days: int = 30,
    ) -> list[PriceTrendPoint]:
        query = select(
            MarketPrice.date,
            func.avg(MarketPrice.modal_price).label("avg_modal_price"),
            func.min(MarketPrice.modal_price).label("min_modal_price"),
            func.max(MarketPrice.modal_price).label("max_modal_price"),
            func.count(MarketPrice.id).label("observations"),
        )
        filters = self._build_filters(crop=crop, district=district, state=state)
        if filters:
            query = query.where(and_(*filters))

        query = query.group_by(MarketPrice.date).order_by(MarketPrice.date.desc()).limit(days)

        result = await session.execute(query)
        rows = result.all()
        rows.reverse()
        return [
            PriceTrendPoint(
                date=row.date,
                avg_modal_price=float(row.avg_modal_price),
                min_modal_price=float(row.min_modal_price),
                max_modal_price=float(row.max_modal_price),
                observations=int(row.observations),
            )
            for row in rows
        ]

    async def get_historical_prices(
        self,
        *,
        session: AsyncSession,
        crop: str,
        district: str,
        limit: int = 30,
    ) -> list[MarketPrice]:
        query = (
            select(MarketPrice)
            .where(
                and_(
                    MarketPrice.crop.ilike(crop.strip()),
                    MarketPrice.district.ilike(district.strip()),
                )
            )
            .order_by(MarketPrice.date.desc())
            .limit(limit)
        )
        result = await session.execute(query)
        rows = list(result.scalars().all())
        rows.reverse()
        return rows

    @staticmethod
    def _build_filters(
        *,
        crop: str | None = None,
        district: str | None = None,
        state: str | None = None,
        mandi_name: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[object]:
        filters: list[object] = []
        if crop:
            filters.append(MarketPrice.crop.ilike(f"%{crop.strip()}%"))
        if district:
            filters.append(MarketPrice.district.ilike(f"%{district.strip()}%"))
        if state:
            filters.append(MarketPrice.state.ilike(f"%{state.strip()}%"))
        if mandi_name:
            filters.append(MarketPrice.mandi_name.ilike(f"%{mandi_name.strip()}%"))
        if start_date:
            filters.append(MarketPrice.date >= start_date)
        if end_date:
            filters.append(MarketPrice.date <= end_date)
        return filters
