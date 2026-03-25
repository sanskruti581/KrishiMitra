from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.deps import DbSession, get_current_user
from app.db.models.user import User
from app.schemas.rating import RatingCreateRequest, RatingResponse, RatingSummaryResponse
from app.services.rating_service import RatingService

router = APIRouter(prefix="/ratings", tags=["ratings"])


def get_rating_service() -> RatingService:
    return RatingService()


@router.post(
    "/",
    response_model=RatingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a post-trade rating",
)
async def create_rating(
    payload: RatingCreateRequest,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    service: RatingService = Depends(get_rating_service),
) -> RatingResponse:
    rating = await service.create_rating(session=session, actor=current_user, payload=payload)
    return RatingResponse.model_validate(rating)


@router.get(
    "/user/{user_id}",
    response_model=list[RatingResponse],
    status_code=status.HTTP_200_OK,
    summary="List ratings received by a user",
)
async def list_user_ratings(
    user_id: UUID,
    session: DbSession,
    service: RatingService = Depends(get_rating_service),
) -> list[RatingResponse]:
    ratings = await service.list_ratings_for_user(session=session, user_id=user_id)
    return [RatingResponse.model_validate(item) for item in ratings]


@router.get(
    "/user/{user_id}/summary",
    response_model=RatingSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Get rating summary for a user",
)
async def get_rating_summary(
    user_id: UUID,
    session: DbSession,
    service: RatingService = Depends(get_rating_service),
) -> RatingSummaryResponse:
    return await service.get_rating_summary(session=session, user_id=user_id)
