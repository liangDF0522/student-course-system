from __future__ import annotations


def test_announcement_list_requires_login(client):
    resp = client.get("/announcements/")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_student_and_teacher_can_read_announcements(client, login):
    login("student", "2024102058", "stu123")
    resp = client.get("/announcements/")
    assert resp.status_code == 200
    text = resp.get_data(as_text=True)
    assert "通知公告" in text
    assert "选课时间提醒" in text
    assert "发布公告" not in text

    client.post("/logout", follow_redirects=True)
    login("teacher", "T1001", "teach123")
    resp = client.get("/announcements/")
    assert resp.status_code == 200
    assert "选课时间提醒" in resp.get_data(as_text=True)


def test_admin_can_publish_and_delete_announcement(client, login, db):
    login("admin", "admin", "admin123")
    page = client.get("/announcements/").get_data(as_text=True)
    assert "发布公告" in page

    resp = client.post(
        "/announcements/add",
        data={
            "title": "补退选安排",
            "content": "补退选时间为本周五 9:00-17:00，请同学们及时处理。",
        },
        follow_redirects=True,
    )
    text = resp.get_data(as_text=True)
    assert "公告已发布" in text
    assert "补退选安排" in text

    row = db.execute(
        "SELECT * FROM announcement WHERE title = '补退选安排'"
    ).fetchone()
    assert row is not None
    assert "本周五" in row["content"]

    log = db.execute(
        "SELECT action, detail FROM operation_log "
        "WHERE action = '发布公告' ORDER BY log_id DESC LIMIT 1"
    ).fetchone()
    assert log is not None
    assert log["detail"] == "补退选安排"

    resp = client.post(
        f"/announcements/{row['announcement_id']}/delete",
        follow_redirects=True,
    )
    assert "公告已删除" in resp.get_data(as_text=True)
    assert (
        db.execute(
            "SELECT 1 FROM announcement WHERE announcement_id = ?",
            (row["announcement_id"],),
        ).fetchone()
        is None
    )


def test_student_cannot_publish_or_delete_announcement(client, login, db):
    announcement = db.execute(
        "SELECT announcement_id FROM announcement LIMIT 1"
    ).fetchone()
    login("student", "2024102058", "stu123")

    resp = client.post(
        "/announcements/add",
        data={"title": "越权公告", "content": "学生不能发布公告。"},
    )
    assert resp.status_code == 403

    resp = client.post(f"/announcements/{announcement['announcement_id']}/delete")
    assert resp.status_code == 403
    assert db.execute(
        "SELECT 1 FROM announcement WHERE title = '越权公告'"
    ).fetchone() is None


def test_announcement_requires_title_and_content(client, login, db):
    before = db.execute("SELECT COUNT(*) AS n FROM announcement").fetchone()["n"]
    login("admin", "admin", "admin123")

    resp = client.post(
        "/announcements/add",
        data={"title": "", "content": "只有内容"},
        follow_redirects=True,
    )
    assert "公告标题不能为空" in resp.get_data(as_text=True)

    resp = client.post(
        "/announcements/add",
        data={"title": "只有标题", "content": ""},
        follow_redirects=True,
    )
    assert "公告内容不能为空" in resp.get_data(as_text=True)

    after = db.execute("SELECT COUNT(*) AS n FROM announcement").fetchone()["n"]
    assert after == before
