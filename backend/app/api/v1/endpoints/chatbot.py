from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Request
from sqlalchemy import select

from app.api.v1.endpoints.auth import rate_limit
from app.chatbot.assistant import answer
from app.chatbot.conversation import owned_session
from app.core.config import get_settings
from app.dependencies import DB, Actor
from app.models import ChatMessage, ChatSession
from app.models.base import utcnow
from app.repositories import chat_repository
from app.repositories.base import paginate
from app.schemas.contracts import (
    ChatInput,
    ChatOut,
    ConversationOut,
    Envelope,
    Page,
    SessionCreate,
    SessionOut,
)
from app.utils.response_utils import ok

router = APIRouter(prefix="/chat", tags=["vitaDrop AI"])


@router.post("/public", response_model=Envelope[ChatOut])
def public(payload: ChatInput, request: Request, db: DB):
    rate_limit(request)
    return ok(answer(db, None, payload.message))


@router.post("/sessions", status_code=201, response_model=Envelope[SessionOut])
def create(payload: SessionCreate, db: DB, actor: Actor):
    session = ChatSession(user_id=actor.id, title=payload.title)
    db.add(session)
    db.flush()
    return ok(session)


@router.get("/sessions", response_model=Envelope[Page[SessionOut]])
def sessions(
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return ok(paginate(db, chat_repository.sessions_for_user(actor.id), page, page_size))


@router.get("/sessions/{session_id}", response_model=Envelope[ConversationOut])
def detail(
    session_id: UUID,
    db: DB,
    actor: Actor,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    session = owned_session(db, actor, session_id)
    messages = paginate(db, chat_repository.messages_for_session(session.id), page, page_size)
    return ok({"session": session, "messages": messages})


@router.post("/sessions/{session_id}/messages", response_model=Envelope[ChatOut])
def message(session_id: UUID, payload: ChatInput, request: Request, db: DB, actor: Actor):
    rate_limit(request)
    session = owned_session(db, actor, session_id)
    rows = list(
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.desc())
            .limit(get_settings().chatbot_max_history)
        )
    )
    history = [{"role": m.role, "content": m.content} for m in reversed(rows)]
    response = answer(db, actor, payload.message, history)
    session.title = payload.message[:80] if not rows else session.title
    session.updated_at = utcnow()
    user_message = ChatMessage(session_id=session.id, role="user", content=payload.message)
    assistant_message = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=response["reply"],
        message_metadata={"mode": response["mode"], "sources": response["sources"]},
    )
    db.add_all([user_message, assistant_message])
    db.flush()
    response.update(session_id=session.id, message_id=assistant_message.id)
    return ok(response)


@router.delete("/sessions/{session_id}", status_code=204)
def delete(session_id: UUID, db: DB, actor: Actor):
    db.delete(owned_session(db, actor, session_id))
