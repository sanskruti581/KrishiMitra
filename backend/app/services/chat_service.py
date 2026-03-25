from __future__ import annotations

from collections import OrderedDict
import uuid

from fastapi import HTTPException, status
from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.chat import ChatMessage
from app.db.models.user import User
from app.schemas.chat import ChatMessageCreateRequest, ConversationSummaryResponse


class ChatService:
    async def send_message(
        self,
        *,
        session: AsyncSession,
        sender: User,
        payload: ChatMessageCreateRequest,
    ) -> ChatMessage:
        if sender.id == payload.receiver_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot message yourself")

        receiver = await session.get(User, payload.receiver_id)
        if receiver is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Receiver not found")

        message = ChatMessage(
            sender_id=sender.id,
            receiver_id=receiver.id,
            message=payload.message.strip(),
            message_type=payload.message_type.strip() or "text",
        )
        session.add(message)
        await session.commit()
        await session.refresh(message)
        return message

    async def list_messages(
        self,
        *,
        session: AsyncSession,
        current_user: User,
        with_user: uuid.UUID | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[ChatMessage]:
        query = select(ChatMessage).where(
            or_(
                ChatMessage.sender_id == current_user.id,
                ChatMessage.receiver_id == current_user.id,
            )
        )
        if with_user is not None:
            query = query.where(
                or_(
                    and_(
                        ChatMessage.sender_id == current_user.id,
                        ChatMessage.receiver_id == with_user,
                    ),
                    and_(
                        ChatMessage.sender_id == with_user,
                        ChatMessage.receiver_id == current_user.id,
                    ),
                )
            )
        query = query.order_by(ChatMessage.created_at.desc()).limit(limit).offset(offset)
        result = await session.execute(query)
        messages = list(result.scalars().all())
        messages.reverse()
        return messages

    async def list_conversations(
        self,
        *,
        session: AsyncSession,
        current_user: User,
        limit: int = 20,
    ) -> list[ConversationSummaryResponse]:
        query = (
            select(ChatMessage)
            .where(
                or_(
                    ChatMessage.sender_id == current_user.id,
                    ChatMessage.receiver_id == current_user.id,
                )
            )
            .order_by(ChatMessage.created_at.desc())
            .limit(max(limit * 10, 50))
        )
        result = await session.execute(query)
        messages = list(result.scalars().all())

        conversations: OrderedDict[uuid.UUID, ConversationSummaryResponse] = OrderedDict()
        for message in messages:
            if message.sender_id == current_user.id:
                other_user_id = message.receiver_id
                sent_by_me = True
            else:
                other_user_id = message.sender_id
                sent_by_me = False

            if other_user_id is None or other_user_id in conversations:
                continue

            conversations[other_user_id] = ConversationSummaryResponse(
                other_user_id=other_user_id,
                last_message=message.message,
                last_message_type=message.message_type,
                last_message_at=message.created_at,
                sent_by_me=sent_by_me,
            )
            if len(conversations) >= limit:
                break
        return list(conversations.values())
