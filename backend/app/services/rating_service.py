from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.order import Order, OrderStatus
from app.db.models.rating import Rating
from app.db.models.user import User
from app.schemas.rating import RatingCreateRequest, RatingSummaryResponse


class RatingService:
    async def create_rating(
        self,
        *,
        session: AsyncSession,
        actor: User,
        payload: RatingCreateRequest,
    ) -> Rating:
        order = await session.get(Order, payload.order_id)
        if order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        if order.status != OrderStatus.completed:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ratings are allowed only after order completion")
        if actor.id not in {order.buyer_id, order.farmer_id}:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to rate this order")

        reviewee_id = order.farmer_id if actor.id == order.buyer_id else order.buyer_id
        role_context = "buyer_to_farmer" if actor.id == order.buyer_id else "farmer_to_buyer"

        existing_result = await session.execute(
            select(Rating).where(
                Rating.order_id == order.id,
                Rating.reviewer_id == actor.id,
            )
        )
        existing = existing_result.scalar_one_or_none()
        if existing is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="You already rated this order")

        rating = Rating(
            order_id=order.id,
            reviewer_id=actor.id,
            reviewee_id=reviewee_id,
            score=payload.score,
            comment=payload.comment,
            role_context=role_context,
        )
        session.add(rating)
        await session.commit()
        await session.refresh(rating)
        return rating

    async def list_ratings_for_user(self, *, session: AsyncSession, user_id) -> list[Rating]:
        result = await session.execute(
            select(Rating)
            .where(Rating.reviewee_id == user_id)
            .order_by(Rating.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_rating_summary(self, *, session: AsyncSession, user_id) -> RatingSummaryResponse:
        result = await session.execute(
            select(
                func.avg(Rating.score).label("average_score"),
                func.count(Rating.id).label("total_ratings"),
            ).where(Rating.reviewee_id == user_id)
        )
        row = result.one()
        average = float(row.average_score) if row.average_score is not None else 0.0
        total = int(row.total_ratings or 0)
        return RatingSummaryResponse(user_id=user_id, average_score=round(average, 2), total_ratings=total)
