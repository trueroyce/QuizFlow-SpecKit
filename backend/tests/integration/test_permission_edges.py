"""Bonus APIs must preserve the original teacher/owner boundary."""
import uuid
from datetime import timedelta

import pytest
from sqlalchemy import text

from tests.builders import scenario, end


def business_state(session):
    # Include every application table except authentication bookkeeping.
    tables = session.execute(text(
        "SELECT tablename FROM pg_tables WHERE schemaname='public' "
        "AND tablename NOT LIKE '%session%' AND tablename NOT LIKE '%login%' "
        "AND tablename NOT LIKE '%rate%' ORDER BY tablename"
    )).scalars().all()
    return {name: session.execute(text(
        f'SELECT row_to_json(t)::text FROM "{name}" t ORDER BY row_to_json(t)::text'
    )).scalars().all() for name in tables}


@pytest.mark.qf("QF-M01-04")
@pytest.mark.parametrize("phase", ["WAITING", "ACTIVE", "ENDED"])
@pytest.mark.parametrize("actor", ["anonymous", "member", "foreign_owner", "logged_out", "idle_expired"])
def test_bonus_permission_matrix_has_no_business_side_effects(app, clients, session, phase, actor):
    s = scenario(clients, start=phase != "WAITING")
    if phase == "ENDED":
        assert end(s).status_code == 200
    teacher = s["teacher"]
    base = f"/api/teacher/activities/{s['id']}"
    # Positive read control: these are real routes and an accessible activity.
    assert teacher.get(base + "/join-link").status_code == 200
    if actor == "foreign_owner":
        session.execute(text("UPDATE activities SET owner_id=:owner WHERE id=:id"),
                        {"owner": uuid.uuid4(), "id": s["id"]})
        session.commit()
        client, expected = teacher, 404
    elif actor == "idle_expired":
        now = app.state.clock()
        app.state.clock = lambda: now + timedelta(hours=9)
        client, expected = teacher, 401
    elif actor == "logged_out":
        saved = teacher.cookies.get("qf_teacher")
        assert teacher.delete("/api/teacher/session").status_code == 204
        teacher.cookies.set("qf_teacher", saved)
        client, expected = teacher, 401
    else:
        client, expected = (s["a1"] if actor == "member" else clients("anonymous")), 401
    routes = [
        ("GET", "/join-link", None), ("GET", "/projection", None),
        ("GET", "/review", None), ("GET", "/export-preview", None),
        ("GET", "/results.csv", None),
        ("PUT", "/mode", {"mode": "CORRECTNESS"}),
        ("PUT", "/judgments", {"questionId": str(uuid.uuid4()),
                               "groupId": s["groups"][0]["id"],
                               "partId": str(uuid.uuid4()), "verdict": "CORRECT"}),
        ("POST", "/publish", None), ("POST", "/rounds", None),
        ("POST", "/archive", None), ("POST", "/unarchive", None),
    ]
    before = business_state(session)
    for method, path, body in routes:
        response = client.request(method, base + path, **({"json": body} if body is not None else {}))
        assert response.status_code == expected, (phase, actor, method, path, response.text)
        for group in s["groups"]:
            assert group["password"] not in response.text
        assert business_state(session) == before, (actor, method, path)
