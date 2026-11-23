"""QF-B01 for Google Sheets sources (2026-11-23, Coco's decision): question text behaves exactly as on the .xlsx route.

Google is the in-memory fake in tests/fake_google.py, whose Drive export returns the same .xlsx bytes the sheet was
built from. So these tests prove the app's own rules (same extraction, off by default, locked after start, next round
inherits, missing text falls back to the number, nothing sent while off). They are not evidence that a real Drive
export keeps the text; that needs a real Google account (docs/bonus-manual-test.md).
"""
from __future__ import annotations

from tests.builders import end, login_teacher, member_of, new_activity, submit
from tests.harness import fixture_workbook
from tests.integration.test_native_sheets import base, begin, choose, google  # noqa: F401  (fixture)
from tests.integration.test_question_text import GROUP, SINGLE, _blank_stem_workbook, _patch, _upload


def _xlsx_preview(clients, data: bytes) -> dict:
    teacher = login_teacher(clients)
    activity = new_activity(teacher, 2)
    preview = _upload(teacher, activity["id"], data)
    return _patch(teacher, activity["id"], {"expectedRevision": preview["revision"], "showQuestionText": True}).json()


def _native(clients, google, data: bytes | None = None, *, confirm: bool = True) -> dict:
    if data is not None:
        google.add_sheet(data, file_id="original-1")
    teacher = login_teacher(clients)
    activity = new_activity(teacher, 2)
    chosen = choose(teacher, activity)
    assert chosen.status_code == 201, chosen.text
    s = {**activity, "teacher": teacher, "preview": chosen.json()}
    if confirm:
        confirmed = teacher.post(f"{base(s)}/mapping/confirm", json={"expectedRevision": chosen.json()["revision"]})
        assert confirmed.status_code == 200, confirmed.text
        s["mappingVersionId"] = confirmed.json()["mappingVersionId"]
        s["preview"] = confirmed.json()
        s["a1"] = member_of(clients, s, "a1", 0)
        s["b1"] = member_of(clients, s, "b1", 1)
    return s


def _turn_on(s: dict):
    mapping = s["teacher"].get(f"{base(s)}/mapping").json()
    return _patch(s["teacher"], s["id"], {"expectedRevision": mapping["revision"], "showQuestionText": True})


def _student_views(preview: dict) -> list[dict]:
    return [{"number": q["displayNumber"], **q["studentView"]} for q in preview["questions"]]


def test_same_template_gives_the_same_text_on_both_routes(clients_factory, app, google):
    from app.main import create_app

    for name in (SINGLE, GROUP):
        data = fixture_workbook(name).read_bytes()
        from_xlsx = _xlsx_preview(clients_factory(create_app(app.state.settings)), data)
        s = _native(clients_factory(create_app(app.state.settings)), google, data, confirm=False)
        from_google = _patch(s["teacher"], s["id"], {"expectedRevision": s["preview"]["revision"], "showQuestionText": True})
        assert from_google.status_code == 200, from_google.text
        assert _student_views(from_google.json()) == _student_views(from_xlsx)
        assert any(v.get("text") or any(v["prompts"]) for v in _student_views(from_xlsx))


def test_google_source_defaults_off_and_sends_no_text(clients, google):
    s = _native(clients, google)
    assert s["preview"]["showQuestionText"] is False
    begin(s)
    for question in s["questions"]:
        assert set(question) <= {"id", "displayNumber", "parts", "sheetName"}
        assert all(set(part) == {"id", "label"} for part in question["parts"])


def test_google_source_can_turn_text_on_without_unconfirming(clients, google):
    s = _native(clients, google)
    toggled = _turn_on(s)
    assert toggled.status_code == 200, toggled.text
    assert toggled.json()["status"] == "CONFIRMED"
    begin(s)
    assert all(q["text"] for q in s["questions"])


def test_google_source_toggle_is_locked_after_start(clients, google):
    s = begin(_native(clients, google))
    response = _turn_on(s)
    assert response.status_code == 409
    assert s["teacher"].get(f"{base(s)}/mapping").json()["showQuestionText"] is False


def test_google_source_missing_text_falls_back_to_the_number(clients, google):
    s = _native(clients, google, _blank_stem_workbook())
    assert _turn_on(s).status_code == 200
    begin(s)
    assert [q["displayNumber"] for q in s["questions"]] == ["1", "2", "3"]
    assert "text" not in s["questions"][1]
    assert s["questions"][0]["text"] == "有題目的一題"


def test_google_next_round_inherits_the_setting(clients, google):
    s = _native(clients, google)
    assert _turn_on(s).status_code == 200
    begin(s)
    assert submit(s["a1"], s, s["questions"][0], "x").status_code == 201
    assert end(s).status_code == 200
    google.add_sheet(fixture_workbook(SINGLE).read_bytes(), file_id="original-2", name="第二份")
    assert s["teacher"].post(f"{base(s)}/rounds").status_code == 201
    chosen = choose(s["teacher"], s, request_id="req-r2", spreadsheet="original-2")
    assert chosen.status_code == 201, chosen.text
    assert chosen.json()["showQuestionText"] is True
