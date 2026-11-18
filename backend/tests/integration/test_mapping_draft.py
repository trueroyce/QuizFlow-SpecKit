"""Feature 007 (bonus BF-09): manual save shows when it was saved, and reopening resumes from it."""
from __future__ import annotations

from datetime import datetime

from tests.builders import login_teacher, new_activity
from tests.harness import fixture_workbook


def _import(teacher) -> tuple[dict, dict]:
    activity = new_activity(teacher)
    preview = teacher.post(
        f"/api/teacher/activities/{activity['id']}/workbooks",
        files={"file": ("notes.xlsx", fixture_workbook("軟工期末專案_單題_範例.xlsx").read_bytes(), "application/octet-stream")},
    )
    assert preview.status_code == 201, preview.text
    return activity, preview.json()


def _questions_with(preview: dict, number: str, anchor: str) -> list[dict]:
    return [
        {
            "displayNumber": q["displayNumber"],
            "worksheetIdentity": q["worksheetIdentity"],
            "parts": [
                {"label": p["label"], "anchor": anchor if q["displayNumber"] == number else p["anchor"], "overwriteConfirmed": False}
                for p in q["parts"]
            ],
        }
        for q in preview["questions"]
    ]


def test_import_reports_saved_time(clients):
    _, preview = _import(login_teacher(clients))
    assert datetime.fromisoformat(preview["savedAt"]).tzinfo is not None


def test_saved_correction_survives_reopening_in_a_new_session(clients):
    teacher = login_teacher(clients)
    activity, preview = _import(teacher)
    first_saved = datetime.fromisoformat(preview["savedAt"])
    original = preview["questions"][0]["parts"][0]["anchor"]
    moved = "A5"  # an empty, unmerged cell of the official single template
    saved = teacher.patch(
        f"/api/teacher/activities/{activity['id']}/mapping",
        json={"expectedRevision": preview["revision"], "questions": _questions_with(preview, "1", moved)},
    )
    assert saved.status_code == 200, saved.text
    assert datetime.fromisoformat(saved.json()["savedAt"]) >= first_saved

    reopened = login_teacher(clients, "teacher-later")  # a new browser session of the same teacher
    view = reopened.get(f"/api/teacher/activities/{activity['id']}/mapping").json()
    saved_anchor = saved.json()["questions"][0]["parts"][0]["anchor"]  # merged cells normalise to their top-left
    assert saved_anchor != original
    assert view["questions"][0]["parts"][0]["anchor"] == saved_anchor
    assert view["savedAt"] == saved.json()["savedAt"]
    assert view["revision"] == saved.json()["revision"]


def test_rejected_save_keeps_the_previous_saved_time(clients):
    teacher = login_teacher(clients)
    activity, preview = _import(teacher)
    stale = teacher.patch(
        f"/api/teacher/activities/{activity['id']}/mapping",
        json={"expectedRevision": preview["revision"] + 5, "questions": _questions_with(preview, "1", "H5")},
    )
    assert stale.status_code == 409
    view = teacher.get(f"/api/teacher/activities/{activity['id']}/mapping").json()
    assert view["savedAt"] == preview["savedAt"]
    assert view["questions"][0]["parts"][0]["anchor"] == preview["questions"][0]["parts"][0]["anchor"]


# ---- 2026-11-17 handbook QF-B09: save targets only the editable round (T168) ----


def test_save_targets_only_the_editable_round_and_a_stale_save_changes_nothing(clients, session):
    from sqlalchemy import text

    from tests.builders import end, scenario, workbook_bytes

    s = scenario(clients)
    teacher, base = s["teacher"], f"/api/teacher/activities/{s['id']}"
    running = teacher.get(f"{base}/mapping").json()
    frozen = teacher.patch(f"{base}/mapping", json={"expectedRevision": running["revision"], "confirmSheetQualifier": True})
    assert frozen.status_code == 409  # round 1 is running: nothing is editable
    end(s)
    assert teacher.post(f"{base}/rounds").status_code == 201
    uploaded = teacher.post(f"{base}/workbooks", files={"file": ("r2.xlsx", workbook_bytes(3), "application/octet-stream")}).json()
    assert uploaded["mappingVersionId"] != s["mappingVersionId"]

    round_one_before = session.execute(
        text("SELECT revision, saved_at FROM mapping_versions WHERE id = :id"), {"id": s["mappingVersionId"]}
    ).one()
    stale = teacher.patch(f"{base}/mapping", json={"expectedRevision": uploaded["revision"] - 1, "confirmSheetQualifier": True})
    assert stale.status_code == 409
    assert teacher.get(f"{base}/mapping").json()["savedAt"] == uploaded["savedAt"]

    saved = teacher.patch(f"{base}/mapping", json={"expectedRevision": uploaded["revision"], "confirmSheetQualifier": True})
    assert saved.status_code == 200, saved.text
    assert saved.json()["mappingVersionId"] == uploaded["mappingVersionId"]
    session.expire_all()
    round_one_after = session.execute(
        text("SELECT revision, saved_at FROM mapping_versions WHERE id = :id"), {"id": s["mappingVersionId"]}
    ).one()
    assert tuple(round_one_after) == tuple(round_one_before)


def test_student_cannot_save_a_mapping(clients):
    from tests.builders import scenario

    s = scenario(clients, start=False)
    mapping = s["teacher"].get(f"/api/teacher/activities/{s['id']}/mapping").json()
    denied = s["a1"].patch(f"/api/teacher/activities/{s['id']}/mapping", json={"expectedRevision": mapping["revision"], "confirmSheetQualifier": True})
    assert denied.status_code == 401
