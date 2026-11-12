"""T020: QF-M02-01..10 and supplementary workbook cases. Oracle comes from fixtures/manifest.json."""
from __future__ import annotations

import hashlib
import io
import json
import zipfile

import openpyxl
import pytest
from sqlalchemy import select

from app.models import Activity, AnswerTarget, MappingVersion, Question, QuestionPart
from app.services import xlsx_adapter as adapter
from app.services.xlsx_adapter import AnswerWrite
from tests.builders import login_teacher, new_activity
from tests.harness import FIXTURES, fixture_workbook

qf = pytest.mark.qf
SINGLE = "軟工期末專案_單題_範例.xlsx"
GROUP = "軟工期末專案_題組_範例.xlsx"
MANIFEST = {e["file"]: e for e in json.loads((FIXTURES / "manifest.json").read_text(encoding="utf-8"))["files"]}


@pytest.fixture
def teacher(clients):
    return login_teacher(clients)


@pytest.fixture
def activity(teacher):
    return new_activity(teacher)


def upload(teacher, activity, name=SINGLE, data=None, filename=None):
    data = fixture_workbook(name).read_bytes() if data is None else data
    return teacher.post(
        f"/api/teacher/activities/{activity['id']}/workbooks",
        files={"file": (filename or name.split("/")[-1], data, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )


def targets_of(preview, include_unselected=False):
    return {q["displayNumber"]: [p["anchor"] for p in q["parts"]] for q in preview["questions"]}


def issue_codes(question):
    return {i["code"] for i in question["issues"]}


def save(teacher, activity, preview, questions=None, **extra):
    body = {"expectedRevision": preview["revision"], **extra}
    if questions is not None:
        body["questions"] = questions
    return teacher.patch(f"/api/teacher/activities/{activity['id']}/mapping", json=body)


def editable(preview):
    return [
        {
            "displayNumber": q["displayNumber"],
            "worksheetIdentity": q["worksheetIdentity"],
            "parts": [{"label": p["label"], "anchor": p["anchor"], "overwriteConfirmed": p["overwriteConfirmed"]} for p in q["parts"]],
        }
        for q in preview["questions"]
    ]


def confirm(teacher, activity, preview, acknowledged=False):
    return teacher.post(
        f"/api/teacher/activities/{activity['id']}/mapping/confirm",
        json={"expectedRevision": preview["revision"], "acknowledgedWarnings": acknowledged},
    )


# QF-M02-01, 02, 03 --------------------------------------------------------

@qf("QF-M02-01")
def test_official_single_template_has_six_questions_and_cells(teacher, activity):
    response = upload(teacher, activity)
    assert response.status_code == 201
    preview = response.json()
    oracle = MANIFEST[SINGLE]
    assert targets_of(preview) == oracle["targets"]
    assert len(preview["questions"]) == oracle["questions"]
    assert all(not q["issues"] for q in preview["questions"])
    assert preview["status"] == "DRAFT"


@qf("QF-M02-01")
def test_official_group_template_is_detected_as_four_questions_six_cells(teacher, activity):
    preview = upload(teacher, activity, GROUP).json()
    oracle = MANIFEST[GROUP]
    assert targets_of(preview) == oracle["targets"]
    assert len(preview["questions"]) == 4
    assert sum(len(q["parts"]) for q in preview["questions"]) == 6


@qf("QF-M02-01")
def test_group_question_is_confirmed_as_one_question_and_never_split(teacher, activity, session):
    preview = upload(teacher, activity, GROUP).json()
    grouped = [q for q in preview["questions"] if len(q["parts"]) == 2]
    assert [q["displayNumber"] for q in grouped] == ["1", "2"]
    assert all(issue_codes(q) == set() for q in preview["questions"])
    response = confirm(teacher, activity, preview)
    assert response.status_code == 200, response.text
    assert session.execute(select(Question)).scalars().all().__len__() == 4
    assert session.execute(select(QuestionPart)).scalars().all().__len__() == 6
    anchors = sorted(session.execute(select(AnswerTarget.canonical_merged_anchor)).scalars())
    assert anchors == sorted(a for cells in MANIFEST[GROUP]["targets"].values() for a in cells)


@qf("QF-M02-02")
def test_question_numbers_stay_as_on_the_worksheet_after_layout_changes(teacher, activity):
    preview = upload(teacher, activity, "variants/single_shifted.xlsx").json()
    assert [q["displayNumber"] for q in preview["questions"]] == ["1", "2", "3", "4", "5", "6"]


@qf("QF-M02-03")
@pytest.mark.parametrize("name", ["variants/single_shifted.xlsx", "variants/group_shifted.xlsx"])
def test_moved_rows_columns_and_renamed_sheet_are_found_again(teacher, activity, name):
    preview = upload(teacher, activity, name).json()
    oracle = MANIFEST[name]
    assert targets_of(preview) == oracle["targets"]
    assert {q["sheetName"] for q in preview["questions"]} == {oracle["sheet"]}
    anchors = {a for parts in targets_of(preview).values() for a in parts}
    assert not anchors & set(oracle.get("old_coordinates_must_not_be_used", []))


@qf("QF-M02-03")
def test_sub_question_labels_are_not_answer_cells(teacher, activity):
    for name in (GROUP, "variants/group_shifted.xlsx"):
        preview = upload(teacher, activity, name).json()
        anchors = {a for parts in targets_of(preview).values() for a in parts}
        assert not anchors & set(MANIFEST[name]["labels_not_answers"])
        labels = [p["label"] for q in preview["questions"] for p in q["parts"] if len(q["parts"]) == 2]
        assert labels == ["（1）", "（2）", "（1）", "（2）"]


# QF-M02-04 ---------------------------------------------------------------

@qf("QF-M02-04")
def test_merged_answer_cell_keeps_sheet_anchor_and_range(teacher, activity):
    preview = upload(teacher, activity, "variants/single_merged_answer.xlsx").json()
    first = preview["questions"][0]
    assert first["sheetName"] == "學習單"
    assert first["parts"][0]["anchor"] == "G5"
    assert first["parts"][0]["mergedRange"] == "G5:H6"


@qf("QF-M02-04")
def test_selecting_inside_a_merged_cell_normalizes_to_its_anchor(teacher, activity):
    preview = upload(teacher, activity).json()
    questions = editable(preview)
    questions[0]["parts"][0]["anchor"] = "H5"
    saved = save(teacher, activity, preview, questions)
    assert saved.status_code == 200
    assert saved.json()["questions"][0]["parts"][0]["anchor"] == "G5"


@qf("QF-M02-04")
def test_confirmed_mapping_has_stable_ids_and_targets(teacher, activity, session):
    preview = upload(teacher, activity, "variants/single_merged_answer.xlsx").json()
    confirmed = confirm(teacher, activity, preview)
    assert confirmed.status_code == 200
    assert confirmed.json()["status"] == "CONFIRMED"
    rows = session.execute(select(AnswerTarget)).scalars().all()
    assert len(rows) == 6
    target = next(r for r in rows if r.canonical_merged_anchor == "G5")
    assert target.merged_range == "G5:H6"
    assert target.sheet_name == "學習單"
    part = session.get(QuestionPart, target.question_part_id)
    assert session.get(Question, part.question_id).display_number == "1"


# QF-M02-05 ---------------------------------------------------------------

@qf("QF-M02-05")
def test_preview_shows_preview_text_and_reason(teacher, activity):
    preview = upload(teacher, activity).json()
    question = preview["questions"][0]
    assert "電腦系統" in question["questionText"]
    assert question["parts"][0]["reason"]
    assert question["parts"][0]["previewText"] == ""
    fetched = teacher.get(f"/api/teacher/activities/{activity['id']}/mapping").json()
    assert fetched["revision"] == preview["revision"]


@qf("QF-M02-05")
def test_teacher_corrects_an_ambiguous_question_and_the_warning_clears(teacher, activity):
    preview = upload(teacher, activity, "variants/formula_cells.xlsx").json()
    second = preview["questions"][1]
    assert "FORMULA_TARGET" in issue_codes(second)
    assert confirm(teacher, activity, preview).status_code == 422

    questions = editable(preview)
    questions[1]["parts"][0]["anchor"] = "I7"
    saved = save(teacher, activity, preview, questions)
    assert saved.status_code == 200
    body = saved.json()
    assert not body["questions"][1]["issues"]
    assert body["questions"][1]["parts"][0]["anchor"] == "I7"
    assert confirm(teacher, activity, body).status_code == 200


@qf("QF-M02-05")
def test_teacher_can_add_and_delete_questions(teacher, activity):
    preview = upload(teacher, activity).json()
    questions = editable(preview)[:-1]
    questions.append({
        "displayNumber": "7",
        "worksheetIdentity": questions[0]["worksheetIdentity"],
        "parts": [{"label": "7", "anchor": "G16", "overwriteConfirmed": False}],
    })
    saved = save(teacher, activity, preview, questions).json()
    assert [q["displayNumber"] for q in saved["questions"]] == ["1", "2", "3", "4", "5", "7"]
    assert saved["questions"][-1]["parts"][0]["anchor"] == "G16"


# QF-M02-06 ---------------------------------------------------------------

@qf("QF-M02-06")
def test_missing_target_blocks_confirmation(teacher, activity):
    preview = upload(teacher, activity).json()
    questions = editable(preview)
    questions[0]["parts"][0]["anchor"] = None
    saved = save(teacher, activity, preview, questions).json()
    assert "MISSING_TARGET" in issue_codes(saved["questions"][0])
    response = confirm(teacher, activity, saved)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_MAPPING"


@qf("QF-M02-06")
@pytest.mark.parametrize(
    "anchor, reason",
    [("ZZ999", "OUT_OF_RANGE"), ("not-a-cell", "OUT_OF_RANGE"), ("C5", "QUESTION_TEXT"), ("B5", "QUESTION_TEXT"), ("G4", "QUESTION_TEXT")],
)
def test_forbidden_targets_are_rejected(teacher, activity, anchor, reason):
    preview = upload(teacher, activity).json()
    questions = editable(preview)
    questions[0]["parts"][0]["anchor"] = anchor
    response = save(teacher, activity, preview, questions)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_MAPPING"
    assert response.json()["error"]["details"]["problems"][0]["reason"] == reason


@qf("QF-M02-06")
def test_question_number_cannot_be_blank(teacher, activity):
    preview = upload(teacher, activity).json()
    questions = editable(preview)
    questions[0]["displayNumber"] = "  "
    response = save(teacher, activity, preview, questions)
    assert response.status_code == 422
    assert response.json()["error"]["details"]["problems"][0]["reason"] == "MISSING_NUMBER"


@qf("QF-M02-06")
def test_sub_question_label_cannot_be_selected(teacher, activity):
    preview = upload(teacher, activity, GROUP).json()
    questions = editable(preview)
    questions[2]["parts"][0]["anchor"] = "G5"
    response = save(teacher, activity, preview, questions)
    assert response.status_code == 422
    assert response.json()["error"]["details"]["problems"][0]["reason"] == "LABEL"


@qf("QF-M02-06")
@qf("QF-S06")
def test_two_questions_cannot_share_a_cell_even_through_a_merged_range(teacher, activity):
    preview = upload(teacher, activity).json()
    questions = editable(preview)
    questions[1]["parts"][0]["anchor"] = "H5"
    response = save(teacher, activity, preview, questions)
    assert response.status_code == 422
    assert response.json()["error"]["details"]["problems"][0]["reason"] == "OVERLAP"


@qf("QF-M02-06")
def test_activity_cannot_start_without_a_confirmed_mapping(teacher, activity):
    response = teacher.post(f"/api/teacher/activities/{activity['id']}/start", json={"mappingVersionId": None})
    assert response.status_code == 422
    preview = upload(teacher, activity).json()
    response = teacher.post(f"/api/teacher/activities/{activity['id']}/start", json={"mappingVersionId": preview["mappingVersionId"]})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_MAPPING"


@qf("QF-M02-06")
def test_cell_with_text_requires_overwrite_confirmation(teacher, activity):
    data = fixture_workbook(SINGLE).read_bytes()
    workbook = openpyxl.load_workbook(io.BytesIO(data))
    workbook.worksheets[0]["I5"] = "請填答案"
    buffer = io.BytesIO()
    workbook.save(buffer)
    preview = upload(teacher, activity, data=buffer.getvalue(), filename="prefilled.xlsx").json()
    questions = editable(preview)
    questions[0]["parts"][0]["anchor"] = "I5"
    denied = save(teacher, activity, preview, questions)
    assert denied.status_code == 422
    assert denied.json()["error"]["details"]["problems"][0]["reason"] == "NEEDS_OVERWRITE_CONFIRMATION"
    questions[0]["parts"][0]["overwriteConfirmed"] = True
    saved = save(teacher, activity, preview, questions)
    assert saved.status_code == 200
    assert saved.json()["questions"][0]["parts"][0]["previewText"] == "請填答案"


# QF-M02-07 ---------------------------------------------------------------

def start(teacher, activity, version):
    return teacher.post(f"/api/teacher/activities/{activity['id']}/start", json={"mappingVersionId": version})


@qf("QF-M02-07")
def test_mapping_is_frozen_after_start(teacher, activity, session):
    preview = upload(teacher, activity).json()
    confirmed = confirm(teacher, activity, preview).json()
    started = start(teacher, activity, confirmed["mappingVersionId"])
    assert started.status_code == 200
    assert started.json()["state"] == "ACTIVE"

    denied = save(teacher, activity, confirmed, editable(confirmed))
    assert denied.status_code == 409
    assert denied.json()["error"]["code"] == "MAPPING_FROZEN"
    assert upload(teacher, activity).status_code == 409
    assert confirm(teacher, activity, confirmed).status_code == 409

    version = session.execute(select(MappingVersion)).scalars().one()
    assert version.status == "FROZEN"
    assert session.execute(select(Activity)).scalars().one().frozen_mapping_version_id == version.id


@qf("QF-M02-07")
def test_editing_a_confirmed_mapping_needs_confirming_again(teacher, activity, session):
    preview = upload(teacher, activity).json()
    confirmed = confirm(teacher, activity, preview).json()
    saved = save(teacher, activity, confirmed, editable(confirmed)).json()
    assert saved["status"] == "DRAFT"
    assert session.execute(select(AnswerTarget)).first() is None
    assert start(teacher, activity, saved["mappingVersionId"]).status_code == 422


@qf("SK-FAIL02")
def test_stale_revision_cannot_overwrite_a_newer_edit(teacher, activity):
    preview = upload(teacher, activity).json()
    first = save(teacher, activity, preview, editable(preview))
    assert first.status_code == 200
    second = save(teacher, activity, preview, editable(preview))
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "REVISION_CONFLICT"


# QF-M02-08, 09 and writer -------------------------------------------------

def open_book(data):
    return openpyxl.load_workbook(io.BytesIO(data))


@qf("QF-M02-08")
def test_only_winner_cells_are_written_and_unanswered_stay_untouched():
    data = fixture_workbook(SINGLE).read_bytes()
    identity = adapter.parse_workbook(data).sheets[0].identity
    output = adapter.write_answers(data, [AnswerWrite(identity, "G5", "CPU"), AnswerWrite(identity, "G9", "IP")])
    sheet = open_book(output).worksheets[0]
    assert sheet["G5"].value == "CPU" and sheet["G9"].value == "IP"
    assert sheet["G7"].value is None and sheet["G15"].value is None


@qf("QF-M02-09")
def test_output_keeps_questions_and_format_and_the_source_is_unchanged():
    path = fixture_workbook(SINGLE)
    data = path.read_bytes()
    before = hashlib.sha256(data).hexdigest()
    identity = adapter.parse_workbook(data).sheets[0].identity
    writes = [AnswerWrite(identity, "G5", "CPU")]
    output = adapter.write_answers(data, writes)
    assert adapter.verify_output(data, output, writes) == []
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before
    source, result = open_book(data).worksheets[0], open_book(output).worksheets[0]
    assert result.title == source.title
    assert result["C5"].value == source["C5"].value
    assert sorted(map(str, result.merged_cells.ranges)) == sorted(map(str, source.merged_cells.ranges))
    assert result.column_dimensions["C"].width == source.column_dimensions["C"].width


@qf("QF-M02-09")
@qf("SK-FMT01")
def test_group_template_output_passes_full_comparison():
    data = fixture_workbook(GROUP).read_bytes()
    identity = adapter.parse_workbook(data).sheets[0].identity
    writes = [AnswerWrite(identity, a, "答案") for a in ("H5", "H6", "G11")]
    output = adapter.write_answers(data, writes)
    assert adapter.verify_output(data, output, writes) == []
    sheet = open_book(output).worksheets[0]
    assert sheet["G5"].value == "（1）" and sheet["H9"].value is None


@qf("SK-FMT01")
def test_comparison_detects_changes_outside_the_written_cells():
    data = fixture_workbook(SINGLE).read_bytes()
    identity = adapter.parse_workbook(data).sheets[0].identity
    writes = [AnswerWrite(identity, "G5", "CPU")]
    book = open_book(adapter.write_answers(data, writes))
    sheet = book.worksheets[0]
    sheet["C7"] = "被改掉的題目"
    sheet.column_dimensions["C"].width = 99
    sheet["G7"] = "沒有勝出者卻被寫入"
    buffer = io.BytesIO()
    book.save(buffer)
    problems = adapter.verify_output(data, buffer.getvalue(), writes)
    text = " ".join(problems)
    assert "C7" in text and "G7" in text and "欄寬" in text


@qf("SK-FMT01")
def test_comparison_detects_real_format_changes():
    from openpyxl.styles import Alignment, Font

    data = fixture_workbook(SINGLE).read_bytes()
    identity = adapter.parse_workbook(data).sheets[0].identity
    writes = [AnswerWrite(identity, "G5", "CPU")]
    book = open_book(adapter.write_answers(data, writes))
    sheet = book.worksheets[0]
    sheet["C5"].alignment = Alignment(vertical="center", wrap_text=True, shrink_to_fit=True)
    sheet["C9"].alignment = Alignment(vertical="top", wrap_text=True)
    sheet["C7"].font = Font(name="Arial", size=30, bold=True)
    sheet["G5"].font = Font(name="Arial", size=30)
    sheet.row_dimensions[9].height = 200
    buffer = io.BytesIO()
    book.save(buffer)
    text = " ".join(adapter.verify_output(data, buffer.getvalue(), writes))
    assert "C5" in text and "C9" in text and "alignment" in text
    assert "C7" in text and "font" in text
    assert "G5" in text, "written cells are not exempt from format checks"
    assert "列高" in text


@qf("SK-FMT01")
def test_answer_in_a_new_cell_keeps_the_column_style():
    data = fixture_workbook("variants/formula_cells.xlsx").read_bytes()
    identity = adapter.parse_workbook(data).sheets[0].identity
    writes = [AnswerWrite(identity, "I7", "答案")]
    assert adapter.verify_output(data, adapter.write_answers(data, writes), writes) == []


@qf("SK-FMT01")
def test_comparison_detects_a_missing_or_wrong_written_cell():
    data = fixture_workbook(SINGLE).read_bytes()
    identity = adapter.parse_workbook(data).sheets[0].identity
    written = adapter.write_answers(data, [AnswerWrite(identity, "G5", "CPU")])
    assert adapter.verify_output(data, written, [AnswerWrite(identity, "G5", "不同")])
    assert adapter.verify_output(data, written, [AnswerWrite(identity, "G7", "CPU")])


@qf("QF-M02-09")
@pytest.mark.parametrize("name", ["variants/single_shifted.xlsx", "variants/single_merged_answer.xlsx", "variants/malicious_text.xlsx"])
def test_variants_round_trip_through_the_writer(name):
    data = fixture_workbook(name).read_bytes()
    parsed = adapter.parse_workbook(data)
    question = parsed.questions[0]
    writes = [AnswerWrite(question.worksheet_identity, question.parts[0].anchor, "答案")]
    assert adapter.verify_output(data, adapter.write_answers(data, writes), writes) == []


# QF-S08 -------------------------------------------------------------------

@qf("QF-S08")
@pytest.mark.parametrize(
    "answer",
    ["=1+1", "+1", "-1", "@SUM(A1:A2)", "<script>alert(1)</script>", "  前後空白  ", "第一行\n第二行", "😀 組合字 é", "007", "'apostrophe", "長" * 2000],
)
def test_answers_are_written_as_literal_text(answer):
    data = fixture_workbook(SINGLE).read_bytes()
    identity = adapter.parse_workbook(data).sheets[0].identity
    writes = [AnswerWrite(identity, "G5", answer)]
    output = adapter.write_answers(data, writes)
    assert adapter.verify_output(data, output, writes) == []
    cell = open_book(output).worksheets[0]["G5"]
    assert cell.value == answer and cell.data_type == "s"


@qf("QF-S08")
def test_untrusted_question_text_stays_literal_in_preview(teacher, activity):
    preview = upload(teacher, activity, "variants/malicious_text.xlsx").json()
    assert targets_of(preview) == MANIFEST["variants/malicious_text.xlsx"]["targets"]
    assert preview["questions"][0]["questionText"].startswith("<script>")
    assert preview["questions"][1]["questionText"].startswith("=1+1")


# QF-M02-10 and rejected files ---------------------------------------------

@qf("QF-M02-10")
@qf("SK-FAIL01")
def test_corrupt_file_is_rejected_with_a_clear_message(teacher, activity, session):
    response = upload(teacher, activity, "variants/corrupt.xlsx")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "UNSUPPORTED_WORKBOOK"
    assert session.execute(select(MappingVersion)).first() is None


@qf("QF-M02-10")
def test_workbook_without_question_numbers_is_rejected(teacher, activity, session):
    response = upload(teacher, activity, "variants/no_question_numbers.xlsx")
    assert response.status_code == 422
    assert "題號" in response.json()["error"]["message"]
    assert session.execute(select(MappingVersion)).first() is None


@qf("QF-M02-10")
def test_export_comparison_failure_is_reported_not_hidden():
    data = fixture_workbook(SINGLE).read_bytes()
    identity = adapter.parse_workbook(data).sheets[0].identity
    with pytest.raises(adapter.WorkbookRejected):
        adapter.write_answers(data, [AnswerWrite("no-such-sheet", "G5", "x")])
    with pytest.raises(adapter.WorkbookRejected):
        adapter.write_answers(b"not a workbook", [AnswerWrite(identity, "G5", "x")])


def zip_with(data: bytes, extra: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as source, zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as target:
        for item in source.infolist():
            target.writestr(item, source.read(item.filename))
        for name, content in extra.items():
            target.writestr(name, content)
    return buffer.getvalue()


@qf("SK-FAIL01")
def test_zip_bomb_is_rejected_by_actual_expanded_size(teacher, activity):
    bomb = zip_with(fixture_workbook(SINGLE).read_bytes(), {"xl/media/padding.bin": b"\0" * (51 * 1024 * 1024)})
    assert len(bomb) < 1024 * 1024
    response = upload(teacher, activity, data=bomb, filename="bomb.xlsx")
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "EXPANSION_TOO_LARGE"


@qf("SK-FAIL01")
def test_file_over_the_size_limit_is_rejected(teacher, activity):
    response = upload(teacher, activity, data=b"x" * (10 * 1024 * 1024 + 1), filename="big.xlsx")
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "FILE_TOO_LARGE"


def test_file_at_the_size_limit_reaches_content_validation(teacher, activity):
    response = upload(teacher, activity, data=b"x" * (10 * 1024 * 1024), filename="exact.xlsx")
    assert response.json()["error"]["code"] == "UNSUPPORTED_WORKBOOK"


@qf("SK-FAIL01")
@pytest.mark.parametrize(
    "extra",
    [
        {"xl/vbaProject.bin": b"macro"},
        {"xl/externalLinks/externalLink1.xml": b"<x/>"},
        {"../evil.txt": b"x"},
        {"xl/evil.xml": b'<!DOCTYPE x [<!ENTITY a "b">]><x>&a;</x>'},
    ],
    ids=["macro", "external-link", "path-traversal", "xml-entity"],
)
def test_dangerous_archive_contents_are_rejected(teacher, activity, extra):
    data = zip_with(fixture_workbook(SINGLE).read_bytes(), extra)
    response = upload(teacher, activity, data=data, filename="danger.xlsx")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "UNSUPPORTED_WORKBOOK"


@qf("SK-FAIL01")
@pytest.mark.parametrize("filename", ["macro.xlsm", "plain.csv", "noext"])
def test_only_xlsx_files_are_accepted(teacher, activity, filename):
    response = upload(teacher, activity, filename=filename)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "UNSUPPORTED_WORKBOOK"


def workbook_with_questions(count: int) -> bytes:
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append(["題號", "題目", "作答"])
    for number in range(1, count + 1):
        sheet.append([number, f"第 {number} 題題目"])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


@pytest.mark.parametrize("count, status", [(50, 201), (51, 422)])
def test_question_limit(teacher, activity, count, status):
    response = upload(teacher, activity, data=workbook_with_questions(count), filename="many.xlsx")
    assert response.status_code == status


@qf("QF-S07")
def test_formula_in_answer_position_is_rejected_and_outside_formula_is_kept(teacher, activity):
    data = fixture_workbook("variants/formula_cells.xlsx").read_bytes()
    preview = upload(teacher, activity, data=data, filename="formula.xlsx").json()
    assert "FORMULA_TARGET" in issue_codes(preview["questions"][1])
    questions = editable(preview)
    questions[1]["parts"][0]["anchor"] = "G7"
    response = save(teacher, activity, preview, questions)
    assert response.status_code == 422
    assert response.json()["error"]["details"]["problems"][0]["reason"] == "FORMULA"

    identity = adapter.parse_workbook(data).sheets[0].identity
    writes = [AnswerWrite(identity, "G5", "x")]
    output = adapter.write_answers(data, writes)
    assert adapter.verify_output(data, output, writes) == []
    assert open_book(output).worksheets[0]["J2"].value == "=SUM(1,2)"


@qf("QF-S07")
def test_unsupported_objects_are_listed_and_must_be_acknowledged(teacher, activity):
    data = zip_with(fixture_workbook(SINGLE).read_bytes(), {"xl/media/image1.png": b"\x89PNG"})
    preview = upload(teacher, activity, data=data, filename="image.xlsx").json()
    assert preview["warnings"]["unsupportedObjects"]
    denied = confirm(teacher, activity, preview)
    assert denied.status_code == 422
    assert denied.json()["error"]["code"] == "WARNINGS_NOT_ACKNOWLEDGED"
    assert confirm(teacher, activity, preview, acknowledged=True).status_code == 200


def test_official_templates_raise_no_object_warning(teacher, activity):
    for name in (SINGLE, GROUP):
        assert upload(teacher, activity, name).json()["warnings"]["unsupportedObjects"] == []


# QF-S05 -------------------------------------------------------------------

@qf("QF-S05")
def test_same_numbers_on_two_sheets_are_flagged_not_defaulted(teacher, activity):
    preview = upload(teacher, activity, "variants/multi_sheet_same_numbers.xlsx").json()
    assert {s["name"] for s in preview["sheets"]} == {"學習單", "學習單B"}
    assert len(preview["questions"]) == 12
    assert all("AMBIGUOUS_SHEET" in issue_codes(q) for q in preview["questions"])
    assert confirm(teacher, activity, preview).status_code == 422


@qf("QF-S05")
def test_choosing_one_sheet_clears_the_ambiguity(teacher, activity, session):
    preview = upload(teacher, activity, "variants/multi_sheet_same_numbers.xlsx").json()
    chosen = next(s["identity"] for s in preview["sheets"] if s["name"] == "學習單B")
    saved = save(teacher, activity, preview, selectedSheets=[chosen])
    assert saved.status_code == 200
    body = saved.json()
    assert {q["sheetName"] for q in body["questions"]} == {"學習單B"}
    assert confirm(teacher, activity, body).status_code == 200
    assert {q.source_sheet for q in session.execute(select(Question)).scalars()} == {"學習單B"}


@qf("QF-S05")
def test_both_sheets_can_be_kept_when_the_teacher_confirms_the_sheet_names(teacher, activity):
    preview = upload(teacher, activity, "variants/multi_sheet_same_numbers.xlsx").json()
    saved = save(teacher, activity, preview, confirmSheetQualifier=True).json()
    assert all(not q["issues"] for q in saved["questions"])
    assert confirm(teacher, activity, saved).status_code == 200


# Permissions and source --------------------------------------------------

@qf("QF-M02-04")
def test_source_is_stored_unchanged(teacher, activity, app, session):
    from app.models import Workbook

    upload(teacher, activity)
    row = session.execute(select(Workbook)).scalars().one()
    data = fixture_workbook(SINGLE).read_bytes()
    assert row.original_hash == hashlib.sha256(data).hexdigest()
    assert row.original_filename == SINGLE
    assert app.state.workbook_store.read(row.immutable_storage_key, row.original_hash) == data


def test_member_cannot_use_mapping_endpoints(teacher, activity, clients):
    student = clients("a1")
    path = f"/api/teacher/activities/{activity['id']}"
    assert upload(student, activity).status_code == 401
    assert student.get(f"{path}/mapping").status_code == 401
    assert student.post(f"{path}/start", json={"mappingVersionId": None}).status_code == 401
