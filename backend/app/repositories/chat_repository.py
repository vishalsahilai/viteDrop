from uuid import UUID

from sqlalchemy import select

from app.models import ChatMessage, ChatSession


def sessions_for_user(user_id: UUID):
    return (
        select(ChatSession)
        .where(ChatSession.user_id == user_id)
        .order_by(ChatSession.updated_at.desc(), ChatSession.id)
    )


def messages_for_session(session_id: UUID, newest_first: bool = False):
    query = select(ChatMessage).where(ChatMessage.session_id == session_id)
    if newest_first:
        return query.order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
    return query.order_by(ChatMessage.created_at, ChatMessage.id)
