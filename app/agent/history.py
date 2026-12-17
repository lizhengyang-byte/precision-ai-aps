"""数智员工会话历史：会话与消息的落库、读取与清理。

历史记录按账号隔离：列表只给本人最近若干条会话，恢复时连同推理链、工具调用与错误一起返回，
前端据此原样还原对话。外部引擎的会话号存在 `ChatSession.agent_session_id`，用于多轮续接。
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session

from ..models_ext import ChatMessage, ChatSession

TITLE_LIMIT = 40
HISTORY_LIMIT = 12


CONTEXT_PREFIX = "> 上下文："


def _title(message: str) -> str:
    text = message or ""
    # 前端「@ 引用上下文」会在正文前加一行前缀，标题只取正文
    if text.startswith(CONTEXT_PREFIX):
        _, _, text = text.partition("\n")
    text = " ".join(text.split())
    return text[:TITLE_LIMIT] + ("…" if len(text) > TITLE_LIMIT else "")


def create_session(db: Session, username: str, message: str, engine: str = "") -> ChatSession:
    chat = ChatSession(username=username, title=_title(message), engine=engine)
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return chat


def get_session(db: Session, chat_id: int | None, username: str) -> ChatSession | None:
    if not chat_id:
        return None
    return (db.query(ChatSession)
            .filter(ChatSession.id == int(chat_id), ChatSession.username == username)
            .first())


def append_message(db: Session, chat: ChatSession, role: str, content: str, *,
                   reasoning: str = "", tools: list | None = None, error: str = "",
                   engine: str = "", seconds: float = 0) -> ChatMessage:
    row = ChatMessage(session_id=chat.id, role=role, content=content or "", reasoning=reasoning or "",
                      tools=tools or [], error=error or "", engine=engine or "",
                      seconds=int(round(seconds or 0)))
    db.add(row)
    chat.updated_at = datetime.now()
    if engine:
        chat.engine = engine
    db.commit()
    return row


def messages(db: Session, chat_id: int) -> list[ChatMessage]:
    return (db.query(ChatMessage)
            .filter(ChatMessage.session_id == int(chat_id))
            .order_by(ChatMessage.id)
            .all())


def as_history(db: Session, chat: ChatSession, limit: int = HISTORY_LIMIT) -> list[dict]:
    """把已落库的消息转成模型上下文（只取 user/assistant 文本）。"""
    rows = messages(db, chat.id)[-limit:]
    return [{"role": r.role, "content": r.content} for r in rows if (r.content or "").strip()]


def serialize_message(row: ChatMessage) -> dict:
    return {
        "id": row.id,
        "role": row.role,
        "content": row.content or "",
        "reasoning": row.reasoning or "",
        "tools": row.tools or [],
        "error": row.error or "",
        "engine": row.engine or "",
        "seconds": row.seconds or 0,
        "created_at": row.created_at.isoformat(timespec="seconds"),
    }


def serialize_session(db: Session, chat: ChatSession) -> dict:
    count = db.query(ChatMessage).filter(ChatMessage.session_id == chat.id).count()
    last = (db.query(ChatMessage)
            .filter(ChatMessage.session_id == chat.id)
            .order_by(ChatMessage.id.desc())
            .first())
    return {
        "id": chat.id,
        "title": chat.title,
        "engine": chat.engine,
        "messages": count,
        "created_at": chat.created_at.isoformat(timespec="seconds"),
        "updated_at": chat.updated_at.isoformat(timespec="seconds"),
        "preview": (last.content or "")[:60] if last else "",
    }


def list_sessions(db: Session, username: str, limit: int = 30) -> list[dict]:
    rows = (db.query(ChatSession)
            .filter(ChatSession.username == username)
            .order_by(ChatSession.updated_at.desc(), ChatSession.id.desc())
            .limit(min(max(limit, 1), 100))
            .all())
    return [serialize_session(db, chat) for chat in rows]


def delete_session(db: Session, chat: ChatSession) -> None:
    db.query(ChatMessage).filter(ChatMessage.session_id == chat.id).delete()
    db.delete(chat)
    db.commit()
