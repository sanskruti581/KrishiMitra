from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.market_price import MarketPrice


def _parse_date(value: date | datetime | str) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    return date.fromisoformat(str(value))


async def ingest_market_prices(session: AsyncSession, rows: Iterable[dict]) -> int:
    processed = 0
    for row in rows:
        market_date = _parse_date(row["date"])
        query = select(MarketPrice).where(
            and_(
                MarketPrice.date == market_date,
                MarketPrice.district == row["district"],
                MarketPrice.mandi_name == row["mandi_name"],
                MarketPrice.crop == row["crop"],
            )
        )
        result = await session.execute(query)
        market_price = result.scalar_one_or_none()
        if market_price is None:
            market_price = MarketPrice(
                date=market_date,
                state=row["state"],
                district=row["district"],
                mandi_name=row["mandi_name"],
                crop=row["crop"],
                min_price=float(row["min_price"]),
                max_price=float(row["max_price"]),
                modal_price=float(row["modal_price"]),
                arrival_qty=float(row["arrival_qty"]) if row.get("arrival_qty") is not None else None,
                source=row.get("source"),
            )
            session.add(market_price)
        else:
            market_price.state = row["state"]
            market_price.min_price = float(row["min_price"])
            market_price.max_price = float(row["max_price"])
            market_price.modal_price = float(row["modal_price"])
            market_price.arrival_qty = float(row["arrival_qty"]) if row.get("arrival_qty") is not None else None
            market_price.source = row.get("source")
        processed += 1

    await session.commit()
    return processed
