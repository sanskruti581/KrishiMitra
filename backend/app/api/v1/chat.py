from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.deps import DbSession, get_current_user
from app.db.models.user import User
from app.schemas.chat import (
    ChatMessageCreateRequest,
    ChatMessageResponse,
    ConversationSummaryResponse,
    GrokChatRequest,
    GrokChatResponse,
)
from app.services.chat_service import ChatService
from app.services.grok_service import GrokService

router = APIRouter(prefix="/chat", tags=["chat"])


def get_chat_service() -> ChatService:
    return ChatService()


def get_grok_service() -> GrokService:
    return GrokService()


@router.post(
    "/messages",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Send a chat message",
)
async def send_message(
    payload: ChatMessageCreateRequest,
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    service: ChatService = Depends(get_chat_service),
) -> ChatMessageResponse:
    message = await service.send_message(session=session, sender=current_user, payload=payload)
    return ChatMessageResponse.model_validate(message)


@router.get(
    "/messages",
    response_model=list[ChatMessageResponse],
    status_code=status.HTTP_200_OK,
    summary="List chat messages",
)
async def list_messages(
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    with_user: UUID | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    service: ChatService = Depends(get_chat_service),
) -> list[ChatMessageResponse]:
    messages = await service.list_messages(
        session=session,
        current_user=current_user,
        with_user=with_user,
        limit=limit,
        offset=offset,
    )
    return [ChatMessageResponse.model_validate(item) for item in messages]


@router.get(
    "/conversations",
    response_model=list[ConversationSummaryResponse],
    status_code=status.HTTP_200_OK,
    summary="List recent conversations",
)
async def list_conversations(
    session: DbSession,
    current_user: Annotated[User, Depends(get_current_user)],
    limit: int = Query(default=20, ge=1, le=100),
    service: ChatService = Depends(get_chat_service),
) -> list[ConversationSummaryResponse]:
    return await service.list_conversations(session=session, current_user=current_user, limit=limit)


@router.post(
    "/grok",
    response_model=GrokChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Ask KrushiMitra AI assistant",
)
async def grok_chat(
    payload: GrokChatRequest,
    session: DbSession,
    _: Annotated[User, Depends(get_current_user)],
    service: GrokService = Depends(get_grok_service),
) -> GrokChatResponse:
    result = await service.answer(session=session, payload=payload)
    return GrokChatResponse(
        answer=result.answer,
        model=result.model,
        provider=result.provider,
        used_tools=result.used_tools,
        context_summary=result.context_summary,
    )
