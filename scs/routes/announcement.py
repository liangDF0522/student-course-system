"""通知公告模块：所有登录用户查看，管理员发布和删除。"""

from __future__ import annotations

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..auth import login_required, roles_required
from ..db import get_db
from ..errors import AdminError
from ..services import announcement_service

bp = Blueprint("announcement", __name__, url_prefix="/announcements")


@bp.route("/")
@login_required
def index():
    db = get_db()
    return render_template(
        "announcement/list.html",
        announcements=announcement_service.list_announcements(db),
    )


@bp.route("/add", methods=["POST"])
@roles_required("admin")
def add():
    try:
        announcement_service.create_announcement(
            get_db(),
            g.user["id"],
            request.form.get("title", ""),
            request.form.get("content", ""),
        )
    except AdminError as exc:
        flash(exc.message, "error")
    else:
        flash("公告已发布。", "success")
    return redirect(url_for("announcement.index"))


@bp.route("/<int:announcement_id>/delete", methods=["POST"])
@roles_required("admin")
def delete(announcement_id: int):
    try:
        announcement_service.delete_announcement(
            get_db(),
            g.user["id"],
            announcement_id,
        )
    except AdminError as exc:
        flash(exc.message, "error")
    else:
        flash("公告已删除。", "success")
    return redirect(url_for("announcement.index"))
