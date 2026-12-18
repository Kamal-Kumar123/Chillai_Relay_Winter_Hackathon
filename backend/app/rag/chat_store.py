"""SQLite persistence for Knowledge chatbot sessions and messages."""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.config import settings


def _db_path() -> Path:
    path = Path(settings.LOCAL_STORAGE_PATH) / "knowledge_chat.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(_db_path()), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_chat_db() -> None:
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                title TEXT NOT NULL DEFAULT 'New chat',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                citations_json TEXT,
                mode TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(session_id) REFERENCES sessions(id) ON DELETE CASCADE
            );
            CREATE INDEX IF NOT EXISTS idx_messages_session
                ON messages(session_id, created_at);
            CREATE INDEX IF NOT EXISTS idx_sessions_user
                ON sessions(user_id, updated_at);
            """
        )


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_session(user_id: str, title: str = "New chat") -> Dict[str, Any]:
    init_chat_db()
    sid = str(uuid.uuid4())
    now = _now()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO sessions (id, user_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (sid, user_id, title, now, now),
        )
    return {"id": sid, "user_id": user_id, "title": title, "created_at": now, "updated_at": now}


def list_sessions(user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    init_chat_db()
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT id, user_id, title, created_at, updated_at
            FROM sessions WHERE user_id = ?
            ORDER BY updated_at DESC LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def get_session(session_id: str, user_id: str) -> Optional[Dict[str, Any]]:
    init_chat_db()
    with _connect() as conn:
        row = conn.execute(
            "SELECT id, user_id, title, created_at, updated_at FROM sessions WHERE id = ? AND user_id = ?",
            (session_id, user_id),
        ).fetchone()
    return dict(row) if row else None


def delete_session(session_id: str, user_id: str) -> bool:
    init_chat_db()
    with _connect() as conn:
        cur = conn.execute(
            "DELETE FROM sessions WHERE id = ? AND user_id = ?",
            (session_id, user_id),
        )
        conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
        return cur.rowcount > 0


def list_messages(session_id: str, limit: int = 200) -> List[Dict[str, Any]]:
    init_chat_db()
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT id, session_id, role, content, citations_json, mode, created_at
            FROM messages WHERE session_id = ?
            ORDER BY created_at ASC LIMIT ?
            """,
            (session_id, limit),
        ).fetchall()
    out = []
    for r in rows:
        item = dict(r)
        raw = item.pop("citations_json", None)
        item["citations"] = json.loads(raw) if raw else []
        out.append(item)
    return out


def add_message(
    session_id: str,
    role: str,
    content: str,
    citations: Optional[List[Dict[str, Any]]] = None,
    mode: Optional[str] = None,
) -> Dict[str, Any]:
    init_chat_db()
    mid = str(uuid.uuid4())
    now = _now()
    cites = json.dumps(citations or [])
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO messages (id, session_id, role, content, citations_json, mode, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (mid, session_id, role, content, cites, mode, now),
        )
        conn.execute(
            "UPDATE sessions SET updated_at = ? WHERE id = ?",
            (now, session_id),
        )
    return {
        "id": mid,
        "session_id": session_id,
        "role": role,
        "content": content,
        "citations": citations or [],
        "mode": mode,
        "created_at": now,
    }


def touch_session_title(session_id: str, title: str) -> None:
    init_chat_db()
    with _connect() as conn:
        conn.execute(
            "UPDATE sessions SET title = ?, updated_at = ? WHERE id = ?",
            (title[:80], _now(), session_id),
        )
