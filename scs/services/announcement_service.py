"""通知公告模块：管理员发布、删除公告，登录用户查看。"""

from __future__ import annotations

import sqlite3
from datetime import datetime

from ..errors import AdminError
from ..models import format_time
from .admin_service import add_log


def list_announcements(db: sqlite3.Connection) -> list[dict]:
    rows = db.execute(
        "SELECT * FROM announcement ORDER BY announcement_id DESC"
    ).fetchall()
    return [dict(row) for row in rows]


def create_announcement(
    db: sqlite3.Connection,
    actor_id: str,
    title: str,
    content: str,
) -> None:
    title = (title or "").strip()
    content = (content or "").strip()
    if not title:
        raise AdminError("INVALID_INPUT", "公告标题不能为空。")
    if not content:
        raise AdminError("INVALID_INPUT", "公告内容不能为空。")
    if len(title) > 80:
        raise AdminError("INVALID_INPUT", "公告标题不能超过 80 个字符。")
    db.execute(
        "INSERT INTO announcement(title, content, created_at) VALUES (?, ?, ?)",
        (title, content, format_time(datetime.now())),
    )
    add_log(db, "admin", actor_id, "发布公告", title)


def delete_announcement(
    db: sqlite3.Connection,
    actor_id: str,
    announcement_id: int,
) -> None:
    row = db.execute(
        "SELECT title FROM announcement WHERE announcement_id = ?",
        (announcement_id,),
    ).fetchone()
    if row is None:
        raise AdminError("NOT_FOUND", "公告不存在。")
    db.execute(
        "DELETE FROM announcement WHERE announcement_id = ?",
        (announcement_id,),
    )
    add_log(db, "admin", actor_id, "删除公告", row["title"])
