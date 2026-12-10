from app.exceptions import require
from app.models import ChatSession
from app.repositories.base import get


def owned_session(db, actor, session_id):
    session = get(db, ChatSession, session_id)
    require(session.user_id == actor.id)
    return session
