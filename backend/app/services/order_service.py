from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.crop_listing import CropListing, ListingStatus
from app.db.models.order import Order, OrderStatus
from app.db.models.user import User, UserRole
from app.schemas.order import OrderCreateRequest, OrderStatusUpdateRequest


class OrderService:
    async def create_order(
        self,
        *,
        session: AsyncSession,
        buyer: User,
        payload: OrderCreateRequest,
    ) -> Order:
        if buyer.role not in {UserRole.buyer, UserRole.admin}:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only buyers can place orders")

        listing = await session.get(CropListing, payload.listing_id)
        if listing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found")
        if listing.farmer_id == buyer.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot order your own listing")
        if listing.status != ListingStatus.active:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Listing is not available for ordering")
        if payload.quantity > listing.quantity:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Requested quantity exceeds listing quantity")

        existing_query = select(Order).where(
            and_(
                Order.listing_id == listing.id,
                Order.buyer_id == buyer.id,
                Order.status.in_([OrderStatus.pending, OrderStatus.accepted, OrderStatus.paid]),
            )
        )
        existing_result = await session.execute(existing_query)
        if existing_result.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An active order already exists for this listing",
            )

        order = Order(
            listing_id=listing.id,
            buyer_id=buyer.id,
            farmer_id=listing.farmer_id,
            quantity=payload.quantity,
            agreed_price=payload.agreed_price,
            status=OrderStatus.pending,
        )
        session.add(order)
        await session.commit()
        await session.refresh(order)
        return order

    async def list_orders(
        self,
        *,
        session: AsyncSession,
        actor: User,
        status_filter: OrderStatus | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Order]:
        query = select(Order)
        filters: list[object] = []
        if actor.role != UserRole.admin:
            filters.append(or_(Order.buyer_id == actor.id, Order.farmer_id == actor.id))
        if status_filter is not None:
            filters.append(Order.status == status_filter)
        if filters:
            query = query.where(and_(*filters))
        query = query.order_by(Order.created_at.desc()).limit(limit).offset(offset)
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_order_by_id(self, *, session: AsyncSession, actor: User, order_id: uuid.UUID) -> Order:
        order = await session.get(Order, order_id)
        if order is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
        if actor.role != UserRole.admin and actor.id not in {order.buyer_id, order.farmer_id}:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to access this order")
        return order

    async def update_status(
        self,
        *,
        session: AsyncSession,
        actor: User,
        order: Order,
        payload: OrderStatusUpdateRequest,
    ) -> Order:
        if payload.status == order.status:
            return order

        self._assert_transition_allowed(actor=actor, order=order, new_status=payload.status, payment_id=payload.payment_id)
        listing = await session.get(CropListing, order.listing_id)
        if listing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found")

        previous_status = order.status
        order.status = payload.status
        if payload.payment_id:
            order.payment_id = payload.payment_id

        if payload.status == OrderStatus.accepted:
            listing.status = ListingStatus.negotiated
        elif payload.status == OrderStatus.rejected:
            if listing.status == ListingStatus.negotiated:
                listing.status = ListingStatus.active
        elif payload.status == OrderStatus.cancelled:
            if previous_status == OrderStatus.accepted and listing.status == ListingStatus.negotiated:
                listing.status = ListingStatus.active
        elif payload.status == OrderStatus.paid:
            listing.status = ListingStatus.negotiated
        elif payload.status == OrderStatus.completed:
            listing.quantity = max(0.0, float(listing.quantity) - float(order.quantity))
            listing.status = ListingStatus.sold if listing.quantity == 0 else ListingStatus.active

        await session.commit()
        await session.refresh(order)
        return order

    @staticmethod
    def _assert_transition_allowed(
        *,
        actor: User,
        order: Order,
        new_status: OrderStatus,
        payment_id: str | None,
    ) -> None:
        if order.status in {OrderStatus.completed, OrderStatus.cancelled, OrderStatus.rejected}:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order is already in a terminal state")

        if actor.role == UserRole.admin:
            return

        if actor.id == order.buyer_id:
            allowed = {
                OrderStatus.cancelled: {OrderStatus.pending, OrderStatus.accepted},
                OrderStatus.paid: {OrderStatus.accepted},
            }
            if new_status not in allowed or order.status not in allowed[new_status]:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Buyer cannot perform this transition")
            if new_status == OrderStatus.paid and not payment_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="payment_id is required when marking an order as paid",
                )
            return

        if actor.id == order.farmer_id:
            allowed = {
                OrderStatus.accepted: {OrderStatus.pending},
                OrderStatus.rejected: {OrderStatus.pending},
                OrderStatus.completed: {OrderStatus.accepted, OrderStatus.paid},
            }
            if new_status not in allowed or order.status not in allowed[new_status]:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Farmer cannot perform this transition")
            return

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to update this order")
