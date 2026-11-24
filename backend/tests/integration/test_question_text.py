"""Feature 006 (bonus BF-01): question text shown to students, .xlsx only, off by default."""
from __future__ import annotations

import io

import openpyxl

from tests.builders import end, login_teacher, new_activity, scenario, submit, submit_parts
from tests.harness import fixture_workbook

GROUP = "軟工期末專案_題組_範例.xlsx"
SINGLE = "軟工期末專案_單題_範例.xlsx"
Q1_PROMPTS = [
    "根據文章第一段，小明升級的電腦「大腦」硬體，其英文簡稱是什麼？",
    "而他安裝的 Windows 負責管理電腦的軟硬體資源，這種系統軟體統稱為什麼？",
]
SINGLE_Q1 = "電腦系統中負責執行程式指令、處理資料的核心硬體元件，通常被稱為電腦的大腦，它的英文縮寫是什麼？"


def _upload(teacher, activity_id: str, data: bytes) -> dict:
    response = teacher.post(
        f"/api/teacher/activities/{activity_id}/workbooks", files={"file": ("notes.xlsx", data, "application/octet-stream")}
    )
    assert response.status_code == 201, response.text
    return response.json()


def _patch(teacher, activity_id: str, body: dict):
    return teacher.patch(f"/api/teacher/activities/{activity_id}/mapping", json=body)


def _started(clients, workbook: bytes, show: bool) -> dict:
    s = scenario(clients, start=False, workbook=workbook)
    base = f"/api/teacher/activities/{s['id']}"
    mapping = s["teacher"].get(f"{base}/mapping").json()
    if show:
        toggled = _patch(s["teacher"], s["id"], {"expectedRevision": mapping["revision"], "showQuestionText": True})
        assert toggled.status_code == 200, toggled.text
        assert toggled.json()["status"] == "CONFIRMED"
    started = s["teacher"].post(f"{base}/start", json={"mappingVersionId": s["mappingVersionId"]})
    assert started.status_code == 200, started.text
    s["questions"] = s["a1"].get(f"/api/activities/{s['id']}/self").json()["questions"]
    return s


def test_new_import_defaults_to_off(clients):
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    preview = _upload(teacher, activity["id"], fixture_workbook(SINGLE).read_bytes())
    assert preview["showQuestionText"] is False


def test_off_keeps_the_student_payload_unchanged(clients):
    s = _started(clients, fixture_workbook(GROUP).read_bytes(), show=False)
    for question in s["questions"]:
        assert set(question) <= {"id", "displayNumber", "parts", "sheetName"}
        for part in question["parts"]:
            assert set(part) == {"id", "label"}


def test_on_shows_stem_for_single_and_part_prompts_for_groups(clients):
    s = _started(clients, fixture_workbook(GROUP).read_bytes(), show=True)
    grouped, single = s["questions"][0], s["questions"][2]
    assert "text" not in grouped  # no invented common stem
    assert [p["prompt"] for p in grouped["parts"]] == Q1_PROMPTS
    assert single["text"].startswith("無論小明寫的高階語言多麼複雜")
    assert all("prompt" not in p for p in single["parts"])


def test_single_template_shows_each_stem(clients):
    s = _started(clients, fixture_workbook(SINGLE).read_bytes(), show=True)
    assert s["questions"][0]["text"] == SINGLE_Q1
    assert len(s["questions"]) == 6 and all(q["text"] for q in s["questions"])


def test_shifted_group_file_still_finds_the_text(clients):
    s = _started(clients, fixture_workbook("variants/group_shifted.xlsx").read_bytes(), show=True)
    grouped = next(q for q in s["questions"] if len(q["parts"]) > 1)
    assert all(p.get("prompt") for p in grouped["parts"])
    assert grouped["parts"][0]["prompt"] != grouped["parts"][1]["prompt"]


def _blank_stem_workbook() -> bytes:
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append(["題號", "題目", "作答"])
    sheet.append([1, "有題目的一題"])
    sheet.append([2, None])  # a real blank stem between structurally identified question rows
    sheet.append([3, "第三題"])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def test_missing_text_falls_back_to_the_number_and_remains_answerable(clients):
    s = _started(clients, _blank_stem_workbook(), show=True)
    assert [q["displayNumber"] for q in s["questions"]] == ["1", "2", "3"]
    assert "text" not in s["questions"][1]
    assert s["questions"][0]["text"] == "有題目的一題"
    assert submit(s["a1"], s, s["questions"][1], "blank-stem-answer").status_code in (200, 201)
    assert end(s).status_code == 200
    export = s["teacher"].post(
        f"/api/teacher/activities/{s['id']}/exports", json={"kind": "xlsx", "operationId": "blank-stem"}
    )
    assert export.status_code == 201, export.text
    data = s["teacher"].get(export.json()["downloadPath"]).content
    assert openpyxl.load_workbook(io.BytesIO(data)).active["C3"].value == "blank-stem-answer"


def test_toggle_is_locked_after_start(clients):
    s = _started(clients, fixture_workbook(SINGLE).read_bytes(), show=False)
    mapping = s["teacher"].get(f"/api/teacher/activities/{s['id']}/mapping").json()
    response = _patch(s["teacher"], s["id"], {"expectedRevision": mapping["revision"], "showQuestionText": True})
    assert response.status_code == 409
    assert s["teacher"].get(f"/api/teacher/activities/{s['id']}/mapping").json()["showQuestionText"] is False


def test_preview_student_view_matches_the_student_payload(clients):
    s = scenario(clients, start=False, workbook=fixture_workbook(GROUP).read_bytes())
    mapping = s["teacher"].get(f"/api/teacher/activities/{s['id']}/mapping").json()
    preview = _patch(s["teacher"], s["id"], {"expectedRevision": mapping["revision"], "showQuestionText": True}).json()
    s["teacher"].post(f"/api/teacher/activities/{s['id']}/start", json={"mappingVersionId": s["mappingVersionId"]})
    student = s["a1"].get(f"/api/activities/{s['id']}/self").json()["questions"]
    for shown, real in zip(preview["questions"], student):
        assert shown["studentView"]["text"] == real.get("text")
        assert shown["studentView"]["prompts"] == [p.get("prompt") for p in real["parts"]]


def test_export_is_identical_with_text_on_or_off(clients_factory, app):
    from app.main import create_app

    written = []
    for show in (False, True):
        get = clients_factory(create_app(app.state.settings))
        s = _started(get, fixture_workbook(GROUP).read_bytes(), show=show)
        submit_parts(s["a1"], s, s["questions"][0], ["CPU", "作業系統"])
        submit(s["b1"], s, s["questions"][2], "0")
        assert end(s).status_code == 200
        export = s["teacher"].post(f"/api/teacher/activities/{s['id']}/exports", json={"kind": "xlsx", "operationId": f"op-{show}"})
        assert export.status_code == 201, export.text
        data = s["teacher"].get(export.json()["downloadPath"]).content
        sheet = openpyxl.load_workbook(io.BytesIO(data)).active
        written.append([[c.value for c in row] for row in sheet.iter_rows()])
    assert written[0] == written[1]


def test_native_source_can_turn_text_on(clients, session):
    """2026-11-23: Google sources follow the .xlsx route (replaces the earlier QUESTION_TEXT_UNSUPPORTED rule)."""
    from sqlalchemy import text as sql

    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    preview = _upload(teacher, activity["id"], fixture_workbook(SINGLE).read_bytes())
    session.execute(
        sql("UPDATE mapping_versions SET draft_document = jsonb_set(draft_document, '{sourceKind}', '\"NATIVE_SHEETS\"') WHERE id = :id"),
        {"id": preview["mappingVersionId"]},
    )
    session.commit()
    response = _patch(teacher, activity["id"], {"expectedRevision": preview["revision"], "showQuestionText": True})
    assert response.status_code == 200, response.text
    assert response.json()["showQuestionText"] is True


# ---- 2026-11-17 handbook QF-B01: the next round keeps the setting (T166) ----


def test_next_round_inherits_the_question_text_setting_and_can_change_before_start(clients):
    """QF-B01 / BF01-R08: round 2 starts with round 1's choice; editable before start, locked after."""
    s = scenario(clients, start=False, workbook=fixture_workbook(GROUP).read_bytes())
    teacher, base = s["teacher"], f"/api/teacher/activities/{s['id']}"
    mapping = teacher.get(f"{base}/mapping").json()
    turned_on = _patch(teacher, s["id"], {"expectedRevision": mapping["revision"], "showQuestionText": True})
    assert turned_on.status_code == 200, turned_on.text
    assert teacher.post(f"{base}/start", json={"mappingVersionId": s["mappingVersionId"]}).status_code == 200
    assert end(s).status_code == 200

    assert teacher.post(f"{base}/rounds").status_code == 201
    round_two = _upload(teacher, s["id"], fixture_workbook(GROUP).read_bytes())
    assert round_two["showQuestionText"] is True  # inherited from round 1

    turned_off = _patch(teacher, s["id"], {"expectedRevision": round_two["revision"], "showQuestionText": False})
    assert turned_off.status_code == 200 and turned_off.json()["showQuestionText"] is False
    confirmed = teacher.post(f"{base}/mapping/confirm", json={"expectedRevision": turned_off.json()["revision"]})
    assert confirmed.status_code == 200, confirmed.text
    started = teacher.post(f"{base}/start", json={"mappingVersionId": confirmed.json()["mappingVersionId"]})
    assert started.status_code == 200, started.text
    locked = _patch(teacher, s["id"], {"expectedRevision": confirmed.json()["revision"], "showQuestionText": True})
    assert locked.status_code == 409
    question = s["a1"].get(f"/api/activities/{s['id']}/self").json()["questions"][0]
    assert "text" not in question and all("prompt" not in p for p in question["parts"])


def test_a_round_one_reimport_still_defaults_to_off(clients):
    """Inheritance is only across rounds: a fresh round-1 import keeps the default (off)."""
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    assert _upload(teacher, activity["id"], fixture_workbook(GROUP).read_bytes())["showQuestionText"] is False


def test_answer_columns_are_not_question_text_and_a_separated_numeric_footer_is_not_a_question(clients):
    book = openpyxl.load_workbook(io.BytesIO(_blank_stem_workbook()))
    sheet = book.active
    sheet["C3"] = "EXISTING-ANSWER-NOT-A-PROMPT"
    sheet["A7"] = 2026
    sheet["C7"] = "FOOTER-NOT-A-QUESTION"
    buffer = io.BytesIO()
    book.save(buffer)
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    preview = _upload(teacher, activity["id"], buffer.getvalue())
    assert [q["displayNumber"] for q in preview["questions"]] == ["1", "2", "3"]
    blank = preview["questions"][1]
    assert blank["questionText"] == ""
    assert blank["studentView"]["text"] is None
    assert "EXISTING-ANSWER-NOT-A-PROMPT" not in str(blank["studentView"])
    assert blank["parts"][0]["anchor"] == "C3"
    assert any(i["code"] == "NEEDS_OVERWRITE_CONFIRMATION" for i in blank["issues"])
    confirm = teacher.post(
        f"/api/teacher/activities/{activity['id']}/mapping/confirm", json={"expectedRevision": preview["revision"]}
    )
    assert confirm.status_code == 422


def test_one_blank_grouped_prompt_does_not_borrow_the_answer_cell(clients):
    book = openpyxl.load_workbook(io.BytesIO(fixture_workbook(GROUP).read_bytes()))
    sheet = book.active
    prompt = next(c for row in sheet.iter_rows() for c in row if c.value == Q1_PROMPTS[1])
    prompt.value = None
    buffer = io.BytesIO()
    book.save(buffer)
    grouped = _started(clients, buffer.getvalue(), show=True)["questions"][0]
    assert grouped["parts"][0]["prompt"] == Q1_PROMPTS[0]
    assert "prompt" not in grouped["parts"][1]
    assert "text" not in grouped


def test_headerless_workbook_keeps_mapping_without_publishing_guessed_text(clients):
    book = openpyxl.Workbook()
    sheet = book.active
    sheet["A1"], sheet["B1"] = 1, "PREFILLED-ANSWER-OR-AMBIGUOUS-TEXT"
    sheet.merge_cells("C1:D1")  # A usable target still exists for legacy mapping.
    buffer = io.BytesIO()
    book.save(buffer)
    result = _started(clients, buffer.getvalue(), show=True)
    assert [q["displayNumber"] for q in result["questions"]] == ["1"]
    assert "text" not in result["questions"][0]
    assert "PREFILLED-ANSWER" not in str(result["questions"])


def test_headerless_number_with_last_column_text_stays_correctable(clients):
    book = openpyxl.Workbook()
    book.active.append([1, "possibly a prompt"])
    buffer = io.BytesIO()
    book.save(buffer)
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    preview = _upload(teacher, activity["id"], buffer.getvalue())
    question = preview["questions"][0]
    assert question["displayNumber"] == "1"
    assert question["questionText"] == ""
    assert any(issue["code"] == "MISSING_TARGET" for issue in question["issues"])


def test_blank_stem_does_not_expose_an_answer_area_formula(clients):
    book = openpyxl.load_workbook(io.BytesIO(_blank_stem_workbook()))
    book.active["C3"] = "=SUM(1,2)"
    buffer = io.BytesIO()
    book.save(buffer)
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    preview = _upload(teacher, activity["id"], buffer.getvalue())
    blank = preview["questions"][1]
    assert blank["displayNumber"] == "2"
    assert blank["questionText"] == ""
    assert "SUM" not in str(blank["studentView"])
    assert any(issue["code"] == "FORMULA_TARGET" for issue in blank["issues"])
