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
