from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import DbSession, get_current_user
from app.db.models.user import User
from app.schemas.user import UserMeResponse, UserMeUpdateRequest
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


def get_user_service() -> UserService:
    return UserService()


@router.get(
    "/me",
    response_model=UserMeResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current logged-in user profile",
)
async def get_me(current_user: Annotated[User, Depends(get_current_user)]) -> UserMeResponse:
    return UserMeResponse.model_validate(current_user)


@router.put(
    "/me",
    response_model=UserMeResponse,
    status_code=status.HTTP_200_OK,
    summary="Update current logged-in user profile",
)
async def update_me(
    payload: UserMeUpdateRequest,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    user_service: UserService = Depends(get_user_service),
) -> UserMeResponse:
    updated_user = await user_service.update_me(session=session, user=current_user, payload=payload)
    return UserMeResponse.model_validate(updated_user)
