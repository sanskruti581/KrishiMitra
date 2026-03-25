from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import DbSession, get_current_user
from app.db.models.order import OrderStatus
from app.db.models.user import User
from app.schemas.order import OrderCreateRequest, OrderResponse, OrderStatusUpdateRequest, PaymentIntentResponse
from app.services.order_service import OrderService
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/orders", tags=["orders"])


def get_order_service() -> OrderService:
    return OrderService()


def get_payment_service() -> PaymentService:
    return PaymentService()


@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order for a listing",
)
async def create_order(
    payload: OrderCreateRequest,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    order = await service.create_order(session=session, buyer=current_user, payload=payload)
    return OrderResponse.model_validate(order)


@router.get(
    "/",
    response_model=list[OrderResponse],
    status_code=status.HTTP_200_OK,
    summary="List current user's orders",
)
async def list_orders(
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    status_filter: OrderStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: OrderService = Depends(get_order_service),
) -> list[OrderResponse]:
    orders = await service.list_orders(
        session=session,
        actor=current_user,
        status_filter=status_filter,
        limit=limit,
        offset=offset,
    )
    return [OrderResponse.model_validate(item) for item in orders]


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Get an order by id",
)
async def get_order_by_id(
    order_id: UUID,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    order = await service.get_order_by_id(session=session, actor=current_user, order_id=order_id)
    return OrderResponse.model_validate(order)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Update order status",
)
async def update_order_status(
    order_id: UUID,
    payload: OrderStatusUpdateRequest,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    order = await service.get_order_by_id(session=session, actor=current_user, order_id=order_id)
    order = await service.update_status(session=session, actor=current_user, order=order, payload=payload)
    return OrderResponse.model_validate(order)


@router.post(
    "/{order_id}/payment-intent",
    response_model=PaymentIntentResponse,
    status_code=status.HTTP_200_OK,
    summary="Create payment intent for an order",
)
async def create_payment_intent(
    order_id: UUID,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    order_service: OrderService = Depends(get_order_service),
    payment_service: PaymentService = Depends(get_payment_service),
) -> PaymentIntentResponse:
    order = await order_service.get_order_by_id(session=session, actor=current_user, order_id=order_id)
    return await payment_service.create_payment_intent(order=order)
