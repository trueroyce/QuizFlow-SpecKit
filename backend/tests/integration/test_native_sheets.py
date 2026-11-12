"""T077/T065 groundwork: native Google Sheets source and completed copy.

Google is the in-memory model in tests/fake_google.py. These tests cover this app's
rules (three separate ids, write guard, string-only answers, check-before-retry).
They are not GS-F01..08 evidence: those need a real Google account and real sheets.
"""
from __future__ import annotations

import pytest
from sqlalchemy import select

from app.models import ExportArtifact, Workbook
from app.services import google_oauth, native_sheets, sheets_adapter
from app.services.sheets_adapter import NativeWrite
from tests.builders import end, login_teacher, member_of, new_activity, scenario, submit, submit_parts
from tests.fake_google import FakeGoogle
from tests.harness import fixture_workbook

SINGLE = "軟工期末專案_單題_範例.xlsx"
TOKEN = "access-token-for-tests"


@pytest.fixture
def google(monkeypatch) -> FakeGoogle:
    fake = FakeGoogle()
    fake.add_folder()
    fake.add_sheet(fixture_workbook(SINGLE).read_bytes())
    monkeypatch.setattr(sheets_adapter, "_send", fake.send)
    monkeypatch.setattr(google_oauth, "access_token_for", lambda db, cipher, settings, teacher_id: TOKEN)
    return fake


def choose(teacher, activity, request_id="req-1", spreadsheet="original-1", folder="folder-1"):
    return teacher.post(
        f"/api/teacher/activities/{activity['id']}/google-source",
        json={"spreadsheetId": spreadsheet, "folderId": folder, "requestId": request_id},
    )


def native_scenario(clients, google, start=True) -> dict:
    teacher = login_teacher(clients)
    activity = new_activity(teacher, 2)
    chosen = choose(teacher, activity)
    assert chosen.status_code == 201, chosen.text
    base = f"/api/teacher/activities/{activity['id']}"
    confirmed = teacher.post(f"{base}/mapping/confirm", json={"expectedRevision": chosen.json()["revision"]})
    assert confirmed.status_code == 200, confirmed.text
    s = {**activity, "teacher": teacher, "mappingVersionId": confirmed.json()["mappingVersionId"], "preview": confirmed.json()}
    s["a1"] = member_of(clients, s, "a1", 0)
    s["b1"] = member_of(clients, s, "b1", 1)
    if start:
        assert teacher.post(f"{base}/start", json={"mappingVersionId": s["mappingVersionId"]}).status_code == 200
        s["questions"] = s["a1"].get(f"/api/activities/{s['id']}/self").json()["questions"]
    return s


def played(clients, google) -> dict:
    """Group A wins question 1 with a formula-looking answer, group B wins question 2."""
    s = native_scenario(clients, google)
    assert submit(s["a1"], s, s["questions"][0], "=1+1").status_code == 201
    assert submit(s["b1"], s, s["questions"][0], "late").status_code == 201
    assert submit(s["b1"], s, s["questions"][1], "007").status_code == 201
    assert end(s).status_code == 200
    s["anchors"] = [q["parts"][0]["anchor"] for q in s["preview"]["questions"]]
    return s


def export(s, operation="op-1", kind="sheets"):
    return s["teacher"].post(f"/api/teacher/activities/{s['id']}/exports", json={"kind": kind, "operationId": operation})


def workbook_row(session) -> Workbook:
    session.expire_all()
    return session.execute(select(Workbook)).scalar_one()


def artifact_row(session) -> ExportArtifact:
    session.expire_all()
    return session.execute(select(ExportArtifact)).scalar_one()


# --- choosing the source ---------------------------------------------------

def test_choosing_a_sheet_makes_a_separate_snapshot_and_the_same_preview_as_xlsx(clients, google, session):
    teacher = login_teacher(clients)
    native = choose(teacher, new_activity(teacher))
    assert native.status_code == 201, native.text
    other = new_activity(teacher)
    uploaded = teacher.post(
        f"/api/teacher/activities/{other['id']}/workbooks",
        files={"file": ("notes.xlsx", fixture_workbook(SINGLE).read_bytes(), "application/octet-stream")},
    ).json()
    body = native.json()
    assert body["sourceKind"] == "NATIVE_SHEETS" and uploaded["sourceKind"] == "XLSX"
    assert len(body["questions"]) == 6
    assert [q["parts"] for q in body["questions"]] == [q["parts"] for q in uploaded["questions"]]

    row = session.execute(select(Workbook).where(Workbook.source_kind == "NATIVE_SHEETS")).scalar_one()
    assert row.original_id == "original-1"
    assert row.snapshot_id not in (None, "original-1")
    assert google.files[row.snapshot_id]["parents"] == ["folder-1"]
    assert row.canonical_structure_fingerprint == sheets_adapter.fingerprint(sheets_adapter.read_grid(TOKEN, row.snapshot_id))
    assert google.count("write") == 0


def test_only_a_native_spreadsheet_and_a_folder_are_accepted(clients, google):
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    google.add_other_file("doc-1")
    assert choose(teacher, activity, spreadsheet="doc-1").json()["error"]["code"] == "UNSUPPORTED_WORKBOOK"
    assert choose(teacher, activity, folder="original-1").json()["error"]["code"] == "INVALID_REQUEST"
    assert choose(teacher, activity, spreadsheet="nope").status_code == 404
    assert google.count("copy") == 0


def test_a_lost_copy_reply_is_checked_before_copying_again(clients, google, session):
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    google.lose_reply_once("copy")
    lost = choose(teacher, activity)
    assert lost.status_code == 503
    assert lost.json()["error"]["code"] == "GOOGLE_RESULT_UNKNOWN" and lost.json()["error"]["retryable"] is True
    assert session.execute(select(Workbook)).first() is None
    again = choose(teacher, activity)
    assert again.status_code == 201, again.text
    assert google.count("copy") == 1
    assert len(google.copies_of("snapshot:")) == 1


def test_source_cannot_change_after_start_and_needs_the_owner(clients, google):
    s = native_scenario(clients, google)
    assert choose(s["teacher"], s, request_id="req-2").json()["error"]["code"] == "MAPPING_FROZEN"
    assert choose(s["a1"], s, request_id="req-3").status_code == 401
    assert clients("stranger").post(
        f"/api/teacher/activities/{s['id']}/google-source", json={"spreadsheetId": "original-1", "folderId": "folder-1", "requestId": "r"}
    ).status_code == 401


def test_choosing_requires_a_linked_account(clients, session):
    teacher = login_teacher(clients)
    response = choose(teacher, new_activity(teacher))
    assert response.status_code in (409, 503)
    assert response.json()["error"]["code"] in ("GOOGLE_NOT_CONNECTED", "GOOGLE_NOT_CONFIGURED")


# --- files this app cannot verify are refused before any copy -----------------

def _first_sheet(google):
    return google.files["original-1"]["sheets"][0]


@pytest.mark.parametrize(
    "plant, label",
    [
        (lambda g: _first_sheet(g).update(charts=[{"chartId": 7}]), "圖表"),
        (lambda g: _first_sheet(g).update(slicers=[{"slicerId": 3}]), "篩選器控制項"),
        (lambda g: _first_sheet(g).update(tables=[{"tableId": "t1"}]), "表格"),
        (lambda g: _first_sheet(g).update(developerMetadata=[{"metadataId": 1}]), "開發人員中繼資料"),
        (lambda g: g.files["original-1"].update(dataSources=[{"dataSourceId": "d1"}]), "外部資料來源"),
        (lambda g: _first_sheet(g)["cells"]["B2"].update(pivotTable={"source": {"sheetId": 100}}), "樞紐分析表"),
        (lambda g: _first_sheet(g)["cells"]["B2"].update(chipRuns=[{"chip": {"personProperties": {"email": "x@example.com"}}}]), "智慧型方塊"),
    ],
)
def test_google_only_objects_are_named_and_refused_without_copying(clients, google, session, plant, label):
    teacher = login_teacher(clients)
    plant(google)
    refused = choose(teacher, new_activity(teacher))
    assert refused.status_code == 422, refused.text
    error = refused.json()["error"]
    assert error["code"] == "UNSUPPORTED_WORKBOOK"
    assert label in error["message"] and error["details"]["objects"] == [label]
    assert google.count("copy") == 0 and google.count("export") == 0
    assert session.execute(select(Workbook)).first() is None


def test_a_sheet_with_too_many_cells_is_refused_without_copying(clients, google, session, monkeypatch):
    teacher = login_teacher(clients)
    grid = sheets_adapter.read_grid(TOKEN, "original-1")
    assert grid["cellCount"] > 6
    monkeypatch.setattr(native_sheets, "MAX_NATIVE_CELLS", grid["cellCount"] - 1)
    refused = choose(teacher, new_activity(teacher))
    assert refused.status_code == 413
    assert refused.json()["error"]["code"] == "FILE_TOO_LARGE"
    assert google.count("copy") == 0
    assert session.execute(select(Workbook)).first() is None
    monkeypatch.setattr(native_sheets, "MAX_NATIVE_CELLS", grid["cellCount"])
    assert choose(teacher, new_activity(teacher), request_id="req-2").status_code == 201


def test_too_many_tabs_are_refused_without_copying(clients, google, monkeypatch):
    teacher = login_teacher(clients)
    monkeypatch.setattr(native_sheets, "MAX_NATIVE_SHEETS", 0)
    refused = choose(teacher, new_activity(teacher))
    assert refused.status_code == 422
    assert refused.json()["error"]["code"] == "UNSUPPORTED_WORKBOOK"
    assert google.count("copy") == 0


def test_object_and_size_checks_do_not_change_the_fingerprint(google):
    before = sheets_adapter.fingerprint(sheets_adapter.read_grid(TOKEN, "original-1"))
    _first_sheet(google).update(charts=[{"chartId": 7}])
    grid = sheets_adapter.read_grid(TOKEN, "original-1")
    assert grid["unsupported"] == ["圖表"]
    assert sheets_adapter.fingerprint(grid) == before


# --- group questions (P1) ---------------------------------------------------

def test_group_template_from_google_is_written_part_by_part_to_the_completed_copy(clients, google, session):
    google.add_sheet(fixture_workbook("軟工期末專案_題組_範例.xlsx").read_bytes(), file_id="original-1")
    s = native_scenario(clients, google)
    q1, _, q3, _ = s["questions"]
    assert [len(q["parts"]) for q in s["questions"]] == [2, 2, 1, 1]
    assert submit_parts(s["a1"], s, q1, ["A 一", "=A 二"]).status_code == 201
    assert submit_parts(s["b1"], s, q1, ["B 一", "B 二"]).status_code == 201
    assert submit(s["b1"], s, q3, "B 三").status_code == 201
    assert end(s).status_code == 200
    done = export(s)
    assert done.status_code == 201, done.text
    completed = artifact_row(session).completed_id
    assert google.cell(completed, "H5")["userEnteredValue"] == {"stringValue": "A 一"}
    assert google.cell(completed, "H6")["userEnteredValue"] == {"stringValue": "=A 二"}
    assert google.cell(completed, "G11")["userEnteredValue"] == {"stringValue": "B 三"}
    assert google.cell(completed, "G5")["userEnteredValue"] == {"stringValue": "（1）"}
    assert "userEnteredValue" not in google.cell(completed, "H8")
    snapshot = workbook_row(session).snapshot_id
    assert "userEnteredValue" not in google.cell(snapshot, "H5")

# --- completed copy ---------------------------------------------------------

def test_completed_copy_holds_only_winning_answers_as_text(clients, google, session):
    s = played(clients, google)
    row = workbook_row(session)
    before = {fid: sheets_adapter.fingerprint(sheets_adapter.read_grid(TOKEN, fid)) for fid in (row.original_id, row.snapshot_id)}

    created = export(s)
    assert created.status_code == 201, created.text
    view = created.json()
    artifact = artifact_row(session)
    assert view["status"] == "COMPLETE" and view["kind"] == "sheets" and view["downloadPath"] is None
    assert view["openUrl"] == f"https://docs.google.com/spreadsheets/d/{artifact.completed_id}/edit"
    assert len({row.original_id, row.snapshot_id, artifact.completed_id}) == 3

    first, second, third = s["anchors"][:3]
    assert google.cell(artifact.completed_id, first)["userEnteredValue"] == {"stringValue": "=1+1"}
    assert google.cell(artifact.completed_id, second)["userEnteredValue"] == {"stringValue": "007"}
    assert google.cell(artifact.completed_id, third) == google.cell(row.snapshot_id, third)
    after = {fid: sheets_adapter.fingerprint(sheets_adapter.read_grid(TOKEN, fid)) for fid in (row.original_id, row.snapshot_id)}
    assert after == before
    assert sorted(artifact.written_cells) == sorted(artifact.expected_write_set) and len(artifact.written_cells) == 2

    status = s["teacher"].get(f"/api/teacher/activities/{s['id']}/exports/{view['id']}")
    assert status.status_code == 200 and status.json()["openUrl"] == view["openUrl"]


def test_same_operation_is_not_repeated_and_xlsx_download_is_refused(clients, google):
    s = played(clients, google)
    first = export(s)
    again = export(s)
    assert again.status_code == 200 and again.json()["id"] == first.json()["id"]
    assert google.count("copy") == 2 and google.count("write") == 1  # snapshot + completed
    refused = export(s, operation="op-xlsx", kind="xlsx")
    assert refused.status_code == 422 and refused.json()["error"]["code"] == "GOOGLE_NATIVE_EXPORT"


def test_sheets_export_is_refused_for_an_uploaded_workbook(clients, google):
    from tests.builders import scenario

    s = scenario(clients)
    assert end(s).status_code == 200
    assert export(s).status_code == 422


def test_no_winners_gives_an_untouched_copy(clients, google, session):
    s = native_scenario(clients, google)
    assert end(s).status_code == 200
    created = export(s)
    assert created.status_code == 201 and created.json()["noWinners"] is True
    assert google.count("write") == 0


@pytest.mark.parametrize("operation", ["copy", "write"])
def test_a_lost_reply_is_unknown_then_verified_without_repeating(clients, google, session, operation):
    s = played(clients, google)
    google.lose_reply_once(operation)
    lost = export(s)
    assert lost.status_code == 503 and lost.json()["error"]["code"] == "GOOGLE_RESULT_UNKNOWN"
    assert artifact_row(session).status == "UNKNOWN"
    pending = s["teacher"].get(f"/api/teacher/activities/{s['id']}/exports/{artifact_row(session).id}").json()
    assert pending["openUrl"] is None

    again = export(s)
    assert again.status_code == 201, again.text
    assert again.json()["status"] == "COMPLETE"
    assert len(google.copies_of("completed:")) == 1
    assert google.count("write") == 1


def test_two_copies_for_one_operation_stay_unknown(clients, google, session):
    s = played(clients, google)
    google.lose_reply_once("copy")
    export(s)
    stray = dict(google.files[google.copies_of("completed:")[0]], id="stray")
    google.files["stray"] = stray
    session.execute(ExportArtifact.__table__.update().values(completed_id=None))
    session.commit()
    again = export(s)
    assert again.status_code == 503 and again.json()["error"]["code"] == "GOOGLE_RESULT_UNKNOWN"
    assert artifact_row(session).status == "UNKNOWN"
    assert google.count("write") == 0


def test_a_changed_snapshot_stops_the_export_before_any_copy(clients, google, session):
    s = played(clients, google)
    row = workbook_row(session)
    google.files[row.snapshot_id]["sheets"][0]["cells"][s["anchors"][3]] = {"userEnteredValue": {"stringValue": "tampered"}}
    refused = export(s)
    assert refused.status_code == 503 and refused.json()["error"]["details"]["reason"] == "SNAPSHOT_CHANGED"
    assert google.copies_of("completed:") == [] and google.count("write") == 0
    assert artifact_row(session).status == "FAILED"


def test_an_externally_edited_copy_is_never_overwritten_or_offered(clients, google, session):
    s = played(clients, google)
    google.lose_reply_once("write")
    export(s)
    completed = artifact_row(session).completed_id
    google.files[completed]["sheets"][0]["cells"]["A1"] = {"userEnteredValue": {"stringValue": "edited by someone"}}
    refused = export(s)
    assert refused.status_code == 503 and refused.json()["error"]["details"]["reason"] == "COMPLETED_DIVERGED"
    assert google.count("write") == 1
    assert artifact_row(session).status == "FAILED"


@pytest.mark.parametrize("status, code", [(403, "GOOGLE_ACCESS_DENIED"), (429, "RATE_LIMITED"), (404, "GOOGLE_FILE_NOT_FOUND")])
def test_google_refusals_are_reported_and_leave_no_link(clients, google, session, status, code):
    s = played(clients, google)
    google.respond_once("copy", status)
    refused = export(s)
    assert refused.status_code == status and refused.json()["error"]["code"] == code
    row = artifact_row(session)
    assert row.status == "FAILED" and row.completed_id is None


def test_members_cannot_export(clients, google):
    s = played(clients, google)
    assert export({**s, "teacher": s["a1"]}).status_code == 401


# --- adapter rules ----------------------------------------------------------

def test_anchor_arithmetic():
    assert sheets_adapter.anchor_indexes("A1") == (0, 0)
    assert sheets_adapter.anchor_indexes("AA10") == (9, 26)
    assert [sheets_adapter.column_letters(i) for i in (0, 25, 26, 701, 702)] == ["A", "Z", "AA", "ZZ", "AAA"]


def test_differences_catch_value_type_format_and_stray_edits():
    def grid(cells):
        return {"namedRanges": [], "sheets": [{"identity": "0:S", "title": "S", "sheetId": 1, "type": "GRID", "size": [10, 5], "merges": [], "rows": [], "columns": [], "cells": cells}]}

    source = grid({"A1": {"v": {"stringValue": "題目"}}, "B1": {"f": {"bold": True}}, "B2": {}})
    write = [NativeWrite("0:S", "B1", "42")]
    good = grid({"A1": {"v": {"stringValue": "題目"}}, "B1": {"v": {"stringValue": "42"}, "f": {"bold": True}}})
    assert sheets_adapter.differences(source, good, write) == []
    as_number = grid({"A1": {"v": {"stringValue": "題目"}}, "B1": {"v": {"numberValue": 42}, "f": {"bold": True}}})
    assert sheets_adapter.differences(source, as_number, write) == ["0:S!B1:value"]
    lost_format = grid({"A1": {"v": {"stringValue": "題目"}}, "B1": {"v": {"stringValue": "42"}}})
    assert sheets_adapter.differences(source, lost_format, write) == ["0:S!B1:format"]
    stray = grid({"A1": {"v": {"stringValue": "改過"}}, "B1": {"v": {"stringValue": "42"}, "f": {"bold": True}}})
    assert sheets_adapter.differences(source, stray, write) == ["0:S!A1"]
    assert sheets_adapter.differences(source, source, write) == ["0:S!B1:value"]
    empty_target = [NativeWrite("0:S", "C3", "x")]
    assert sheets_adapter.differences(source, source, empty_target) == ["0:S!C3:value"]


# Output folder sharing: advisory only (2026-11-12). The permissions field has not been
# tried against real Google under drive.file, so anything unreadable must never block.

@pytest.mark.parametrize(
    ("permissions", "status", "expected"),
    [
        ([{"type": "user", "role": "owner"}], None, "PRIVATE"),
        ([{"type": "user", "role": "owner"}, {"type": "anyone", "role": "reader"}], None, "PUBLIC"),
        ([{"type": "domain", "role": "reader"}], None, "DOMAIN"),
        (None, None, "UNKNOWN"),  # Google left the field out
        (None, 403, "UNKNOWN"),  # Google refused to tell
        (None, 500, "UNKNOWN"),
    ],
)
def test_output_folder_sharing_is_reported_but_never_blocks(clients, google, permissions, status, expected):
    google.set_sharing("folder-1", permissions, status=status)
    teacher = login_teacher(clients)
    activity = new_activity(teacher, 2)
    chosen = choose(teacher, activity)
    assert chosen.status_code == 201, chosen.text
    assert chosen.json()["warnings"]["outputFolderSharing"] == expected
    base = f"/api/teacher/activities/{activity['id']}"
    kept = teacher.get(f"{base}/mapping").json()
    assert kept["warnings"]["outputFolderSharing"] == expected
    confirmed = teacher.post(f"{base}/mapping/confirm", json={"expectedRevision": kept["revision"]})
    assert confirmed.status_code == 200, confirmed.text
    assert confirmed.json()["warnings"]["outputFolderSharing"] == expected
    assert google.count("copy") == 1


def test_uploaded_workbooks_carry_no_folder_warning(clients):
    s = scenario(clients, start=False)
    preview = s["teacher"].get(f"/api/teacher/activities/{s['id']}/mapping").json()
    assert "outputFolderSharing" not in preview["warnings"]
