"""Native Google Sheets: the source snapshot, and writing the winning answers back to the original.

Google is the in-memory model in tests/fake_google.py. These tests cover this app's rules:
the snapshot is the backup and is never written; answers go into the original's answer
cells only; a target someone else changed stops the write; other edits are kept and
reported; readback; check-before-retry; restore; scope and edit-permission checks; rounds
and the correctness-mode publication gate (course rule + TA notice 2026-11-17, see
docs/sources/ and the constitution section on writing back to the original).
They are not GS-F01..08 evidence: those need a real Google account and real sheets.
"""
from __future__ import annotations

from datetime import datetime, timezone

import pytest
from sqlalchemy import select

from app.models import ExportArtifact, GoogleAccount, Workbook
from app.services import google_oauth, native_sheets, sheets_adapter
from app.services.auth import TEACHER_ID
from app.services.sheets_adapter import NativeWrite
from tests.builders import end, login_teacher, member_of, new_activity, scenario, submit, submit_parts
from tests.fake_google import FakeGoogle
from tests.harness import fixture_workbook

SINGLE = "軟工期末專案_單題_範例.xlsx"
GROUP = "軟工期末專案_題組_範例.xlsx"
TOKEN = "access-token-for-tests"


def link_account(session, scope: str = google_oauth.SCOPE) -> None:
    """The teacher's stored Google grant, as the OAuth callback would leave it."""
    session.expire_all()
    account = session.get(GoogleAccount, TEACHER_ID)
    now = datetime.now(timezone.utc)
    if account is None:
        session.add(GoogleAccount(teacher_id=TEACHER_ID, google_email=None, scope=scope, encrypted_refresh_token=b"x", connected_at=now, updated_at=now))
    else:
        account.scope = scope
    session.commit()


@pytest.fixture
def google(monkeypatch, session) -> FakeGoogle:
    fake = FakeGoogle()
    fake.add_folder()
    fake.add_sheet(fixture_workbook(SINGLE).read_bytes())
    monkeypatch.setattr(sheets_adapter, "_send", fake.send)
    monkeypatch.setattr(google_oauth, "access_token_for", lambda db, cipher, settings, teacher_id: TOKEN)
    link_account(session)
    return fake


def choose(teacher, activity, request_id="req-1", spreadsheet="original-1", folder="folder-1"):
    return teacher.post(
        f"/api/teacher/activities/{activity['id']}/google-source",
        json={"spreadsheetId": spreadsheet, "folderId": folder, "requestId": request_id},
    )


def base(s: dict) -> str:
    return f"/api/teacher/activities/{s['id']}"


def native_scenario(clients, google, start=True) -> dict:
    teacher = login_teacher(clients)
    activity = new_activity(teacher, 2)
    chosen = choose(teacher, activity)
    assert chosen.status_code == 201, chosen.text
    confirmed = teacher.post(f"{base(activity)}/mapping/confirm", json={"expectedRevision": chosen.json()["revision"]})
    assert confirmed.status_code == 200, confirmed.text
    s = {**activity, "teacher": teacher, "mappingVersionId": confirmed.json()["mappingVersionId"], "preview": confirmed.json()}
    s["a1"] = member_of(clients, s, "a1", 0)
    s["b1"] = member_of(clients, s, "b1", 1)
    if start:
        begin(s)
    return s


def begin(s: dict) -> dict:
    assert s["teacher"].post(f"{base(s)}/start", json={"mappingVersionId": s["mappingVersionId"]}).status_code == 200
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


def export(s, operation="op-1", kind="sheets", round_number=None):
    body = {"kind": kind, "operationId": operation, **({"round": round_number} if round_number is not None else {})}
    return s["teacher"].post(f"{base(s)}/exports", json=body)


def restore(s, export_id, operation="restore-1"):
    return s["teacher"].post(f"{base(s)}/exports/{export_id}/restore", json={"operationId": operation})


def workbook_row(session) -> Workbook:
    session.expire_all()
    return session.execute(select(Workbook)).scalar_one()


def artifact_row(session, kind: str = "NATIVE_SHEETS") -> ExportArtifact:
    session.expire_all()
    return session.execute(select(ExportArtifact).where(ExportArtifact.kind == kind)).scalar_one()


def grid(file_id: str) -> dict:
    return sheets_adapter.read_grid(TOKEN, file_id)


def value(google, file_id, anchor):
    return google.cell(file_id, anchor).get("userEnteredValue")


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
    assert row.canonical_structure_fingerprint == sheets_adapter.fingerprint(grid(row.snapshot_id))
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


# GSI-R01 (T176): the answers will be written back, so a sheet the teacher cannot edit, or a
# grant without a write scope, is refused before any snapshot is made.

@pytest.mark.parametrize("scope", ["openid email", "https://www.googleapis.com/auth/drive.readonly openid email"])
def test_import_needs_a_write_scope_before_any_copy(clients, google, session, scope):
    link_account(session, scope)
    teacher = login_teacher(clients)
    refused = choose(teacher, new_activity(teacher))
    assert refused.status_code == 403, refused.text
    assert refused.json()["error"]["code"] == "GOOGLE_SCOPE_INSUFFICIENT"
    assert google.count("copy") == 0
    assert session.execute(select(Workbook)).first() is None


@pytest.mark.parametrize(
    "scope",
    ["https://www.googleapis.com/auth/drive.file openid email", "https://www.googleapis.com/auth/drive", "https://www.googleapis.com/auth/spreadsheets openid"],
)
def test_any_scope_that_can_write_is_accepted(clients, google, session, scope):
    link_account(session, scope)
    teacher = login_teacher(clients)
    assert choose(teacher, new_activity(teacher)).status_code == 201


def test_import_needs_edit_permission_on_the_original_before_any_copy(clients, google, session):
    google.files["original-1"]["canEdit"] = False
    teacher = login_teacher(clients)
    refused = choose(teacher, new_activity(teacher))
    assert refused.status_code == 403, refused.text
    assert refused.json()["error"]["code"] == "GOOGLE_NO_EDIT_PERMISSION"
    assert "編輯權" in refused.json()["error"]["message"]
    assert google.count("copy") == 0
    assert session.execute(select(Workbook)).first() is None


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
    whole = grid("original-1")
    assert whole["cellCount"] > 6
    monkeypatch.setattr(native_sheets, "MAX_NATIVE_CELLS", whole["cellCount"] - 1)
    refused = choose(teacher, new_activity(teacher))
    assert refused.status_code == 413
    assert refused.json()["error"]["code"] == "FILE_TOO_LARGE"
    assert google.count("copy") == 0
    assert session.execute(select(Workbook)).first() is None
    monkeypatch.setattr(native_sheets, "MAX_NATIVE_CELLS", whole["cellCount"])
    assert choose(teacher, new_activity(teacher), request_id="req-2").status_code == 201


def test_too_many_tabs_are_refused_without_copying(clients, google, monkeypatch):
    teacher = login_teacher(clients)
    monkeypatch.setattr(native_sheets, "MAX_NATIVE_SHEETS", 0)
    refused = choose(teacher, new_activity(teacher))
    assert refused.status_code == 422
    assert refused.json()["error"]["code"] == "UNSUPPORTED_WORKBOOK"
    assert google.count("copy") == 0


def test_object_and_size_checks_do_not_change_the_fingerprint(google):
    before = sheets_adapter.fingerprint(grid("original-1"))
    _first_sheet(google).update(charts=[{"chartId": 7}])
    whole = grid("original-1")
    assert whole["unsupported"] == ["圖表"]
    assert sheets_adapter.fingerprint(whole) == before


# --- writing back to the original (GSW-R01..R06, T179) ------------------------

def test_write_back_changes_only_the_winning_targets_of_the_original(clients, google, session):
    s = played(clients, google)
    row = workbook_row(session)
    snapshot_before = sheets_adapter.fingerprint(grid(row.snapshot_id))
    copies_before = google.count("copy")

    created = export(s)
    assert created.status_code == 201, created.text
    view = created.json()
    assert view["status"] == "COMPLETE" and view["kind"] == "sheets" and view["downloadPath"] is None
    assert view["writtenCells"] == 2 and view["otherChanges"] == 0 and view["noWinners"] is False
    assert view["openUrl"] == "https://docs.google.com/spreadsheets/d/original-1/edit"
    assert google.count("copy") == copies_before  # no completed copy any more

    first, second, third = s["anchors"][:3]
    assert value(google, "original-1", first) == {"stringValue": "=1+1"}  # text, never a formula
    assert value(google, "original-1", second) == {"stringValue": "007"}
    assert google.cell("original-1", third) == google.cell(row.snapshot_id, third)
    writes = [NativeWrite("0:" + grid("original-1")["sheets"][0]["title"], a, t) for a, t in ((first, "=1+1"), (second, "007"))]
    assert sheets_adapter.differences(grid(row.snapshot_id), grid("original-1"), writes) == []
    assert sheets_adapter.fingerprint(grid(row.snapshot_id)) == snapshot_before

    artifact = artifact_row(session)
    assert artifact.target_id == "original-1"
    assert sorted(artifact.written_cells) == sorted(artifact.expected_write_set) and len(artifact.written_cells) == 2
    assert set(artifact.snapshot_values) == {f"{identity}!{anchor}" for identity, anchor in artifact.expected_write_set}
    status = s["teacher"].get(f"{base(s)}/exports/{view['id']}")
    assert status.status_code == 200 and status.json()["openUrl"] == view["openUrl"]


def test_group_template_is_written_part_by_part_into_the_original(clients, google, session):
    google.add_sheet(fixture_workbook(GROUP).read_bytes(), file_id="original-1")
    s = native_scenario(clients, google)
    q1, _, q3, _ = s["questions"]
    assert [len(q["parts"]) for q in s["questions"]] == [2, 2, 1, 1]
    assert submit_parts(s["a1"], s, q1, ["A 一", "=A 二"]).status_code == 201
    assert submit_parts(s["b1"], s, q1, ["B 一", "B 二"]).status_code == 201
    assert submit(s["b1"], s, q3, "B 三").status_code == 201
    assert end(s).status_code == 200
    assert export(s).status_code == 201
    assert value(google, "original-1", "H5") == {"stringValue": "A 一"}
    assert value(google, "original-1", "H6") == {"stringValue": "=A 二"}
    assert value(google, "original-1", "G11") == {"stringValue": "B 三"}
    assert value(google, "original-1", "G5") == {"stringValue": "（1）"}
    assert value(google, "original-1", "H8") is None
    assert value(google, workbook_row(session).snapshot_id, "H5") is None


def test_same_operation_writes_once_and_xlsx_download_is_refused(clients, google):
    s = played(clients, google)
    first = export(s)
    again = export(s)
    assert again.status_code == 200 and again.json()["id"] == first.json()["id"]
    assert google.count("write") == 1
    refused = export(s, operation="op-xlsx", kind="xlsx")
    assert refused.status_code == 422 and refused.json()["error"]["code"] == "GOOGLE_NATIVE_EXPORT"


def test_a_second_operation_finds_the_answers_already_there_and_does_not_write_again(clients, google):
    s = played(clients, google)
    assert export(s).status_code == 201
    again = export(s, operation="op-2")
    assert again.status_code == 201 and again.json()["status"] == "COMPLETE"
    assert google.count("write") == 1


def test_sheets_export_is_refused_for_an_uploaded_workbook(clients, google):
    s = scenario(clients)
    assert end(s).status_code == 200
    assert export(s).status_code == 422


def test_no_winners_writes_nothing(clients, google, session):
    s = native_scenario(clients, google)
    assert end(s).status_code == 200
    created = export(s)
    assert created.status_code == 201 and created.json()["noWinners"] is True and created.json()["writtenCells"] == 0
    assert google.count("write") == 0


def test_a_lost_write_reply_is_unknown_then_confirmed_without_writing_again(clients, google, session):
    s = played(clients, google)
    google.lose_reply_once("write")
    lost = export(s)
    assert lost.status_code == 503 and lost.json()["error"]["code"] == "GOOGLE_RESULT_UNKNOWN"
    assert artifact_row(session).status == "UNKNOWN"
    pending = s["teacher"].get(f"{base(s)}/exports/{artifact_row(session).id}").json()
    assert pending["openUrl"] is None

    again = export(s)
    assert again.status_code == 201, again.text
    assert again.json()["status"] == "COMPLETE" and again.json()["writtenCells"] == 2
    assert google.count("write") == 1


def test_a_write_that_never_happened_is_written_once_on_retry(clients, google):
    s = played(clients, google)
    google.respond_once("write", 500)
    assert export(s).json()["error"]["code"] == "GOOGLE_RESULT_UNKNOWN"
    again = export(s)
    assert again.status_code == 201 and again.json()["status"] == "COMPLETE"
    assert google.count("write") == 2  # the refused attempt, then the real one
    assert value(google, "original-1", s["anchors"][0]) == {"stringValue": "=1+1"}


def test_a_partly_written_original_is_completed_without_rewriting(clients, google, monkeypatch):
    s = played(clients, google)
    google.edit_cell("original-1", s["anchors"][0], "=1+1")  # as if only the first cell had landed
    created = export(s)
    assert created.status_code == 201, created.text
    assert value(google, "original-1", s["anchors"][1]) == {"stringValue": "007"}
    assert google.count("write") == 1


def test_a_target_changed_by_someone_stops_everything(clients, google, session):
    s = played(clients, google)
    google.edit_cell("original-1", s["anchors"][1], "老師手動填的")
    refused = export(s)
    assert refused.status_code == 409, refused.text
    error = refused.json()["error"]
    assert error["code"] == "TARGET_CHANGED"
    assert [cell["anchor"] for cell in error["details"]["cells"]] == [s["anchors"][1]]
    assert google.count("write") == 0
    assert value(google, "original-1", s["anchors"][0]) is None
    assert value(google, "original-1", s["anchors"][1]) == {"stringValue": "老師手動填的"}
    assert artifact_row(session).status == "FAILED"


def test_other_edits_in_the_original_are_kept_and_reported(clients, google):
    s = played(clients, google)
    google.edit_cell("original-1", "A1", "老師改了標題")
    google.edit_cell("original-1", "Z40", "備註")
    created = export(s)
    assert created.status_code == 201, created.text
    assert created.json()["otherChanges"] == 2
    assert value(google, "original-1", "A1") == {"stringValue": "老師改了標題"}
    assert value(google, "original-1", "Z40") == {"stringValue": "備註"}
    assert value(google, "original-1", s["anchors"][0]) == {"stringValue": "=1+1"}


def test_a_readback_that_does_not_match_is_never_shown_as_done(clients, google, session, monkeypatch):
    s = played(clients, google)
    real = sheets_adapter.write_answers
    monkeypatch.setattr(
        sheets_adapter, "write_answers", lambda token, sid, g, writes: real(token, sid, g, [NativeWrite(w.worksheet_identity, w.anchor, w.text + "?") for w in writes])
    )
    refused = export(s)
    assert refused.status_code == 503 and refused.json()["error"]["details"]["reason"] == "VERIFY_FAILED"
    assert artifact_row(session).status == "FAILED"
    assert s["teacher"].get(f"{base(s)}/exports/{artifact_row(session).id}").json()["openUrl"] is None


def test_a_non_target_change_during_the_write_fails_the_readback(clients, google, session, monkeypatch):
    s = played(clients, google)
    real = sheets_adapter.write_answers

    def write_and_disturb(token, sid, g, writes):
        real(token, sid, g, writes)
        google.edit_cell(sid, "A1", "同時被改")

    monkeypatch.setattr(sheets_adapter, "write_answers", write_and_disturb)
    refused = export(s)
    assert refused.status_code == 503 and refused.json()["error"]["details"]["reason"] == "VERIFY_FAILED"


def test_a_changed_snapshot_stops_the_export_before_any_write(clients, google, session):
    s = played(clients, google)
    row = workbook_row(session)
    google.files[row.snapshot_id]["sheets"][0]["cells"][s["anchors"][3]] = {"userEnteredValue": {"stringValue": "tampered"}}
    refused = export(s)
    assert refused.status_code == 503 and refused.json()["error"]["details"]["reason"] == "SNAPSHOT_CHANGED"
    assert google.count("write") == 0
    assert artifact_row(session).status == "FAILED"


def test_a_renamed_or_removed_tab_in_the_original_stops_the_export(clients, google, session):
    s = played(clients, google)
    google.files["original-1"]["sheets"][0]["title"] = "改了名字"
    refused = export(s)
    assert refused.status_code == 409 and refused.json()["error"]["code"] == "SOURCE_CHANGED"
    assert google.count("write") == 0


def test_a_deleted_original_is_reported(clients, google, session):
    s = played(clients, google)
    del google.files["original-1"]
    refused = export(s)
    assert refused.status_code == 404 and refused.json()["error"]["code"] == "GOOGLE_FILE_NOT_FOUND"
    assert google.count("write") == 0


def test_write_back_needs_a_write_scope(clients, google, session):
    s = played(clients, google)
    link_account(session, "openid email")
    refused = export(s)
    assert refused.status_code == 403 and refused.json()["error"]["code"] == "GOOGLE_SCOPE_INSUFFICIENT"
    assert google.count("write") == 0


def test_write_back_needs_edit_permission(clients, google, session):
    s = played(clients, google)
    google.files["original-1"]["canEdit"] = False
    refused = export(s)
    assert refused.status_code == 403 and refused.json()["error"]["code"] == "GOOGLE_NO_EDIT_PERMISSION"
    assert google.count("write") == 0


@pytest.mark.parametrize("status, code", [(403, "GOOGLE_ACCESS_DENIED"), (429, "RATE_LIMITED"), (404, "GOOGLE_FILE_NOT_FOUND")])
def test_google_refusals_are_reported_and_leave_no_link(clients, google, session, status, code):
    s = played(clients, google)
    google.respond_once("write", status)
    refused = export(s)
    assert refused.status_code == status and refused.json()["error"]["code"] == code
    assert artifact_row(session).status == "FAILED"


def test_members_cannot_export(clients, google):
    s = played(clients, google)
    assert export({**s, "teacher": s["a1"]}).status_code == 401


# --- rounds and correctness mode (GSW-R10, T181) ---------------------------

def test_each_round_writes_its_own_original(clients, google, session):
    s = played(clients, google)
    google.add_sheet(fixture_workbook(SINGLE).read_bytes(), file_id="original-2", name="第二份")
    assert s["teacher"].post(f"{base(s)}/rounds").status_code == 201
    chosen = choose(s["teacher"], s, request_id="req-r2", spreadsheet="original-2")
    assert chosen.status_code == 201, chosen.text
    confirmed = s["teacher"].post(f"{base(s)}/mapping/confirm", json={"expectedRevision": chosen.json()["revision"]})
    s2 = begin({**s, "mappingVersionId": confirmed.json()["mappingVersionId"]})
    assert submit(s2["b1"], s2, s2["questions"][0], "第二輪").status_code == 201
    assert end(s2).status_code == 200

    rounds = s["teacher"].get(f"{base(s)}/snapshot").json()["round"]["rounds"]
    assert [r["sourceKind"] for r in rounds] == ["NATIVE_SHEETS", "NATIVE_SHEETS"]

    second = export(s, "op-r2", round_number=2)
    assert second.status_code == 201, second.text
    assert second.json()["openUrl"].endswith("/original-2/edit")
    assert value(google, "original-2", s["anchors"][0]) == {"stringValue": "第二輪"}
    assert value(google, "original-1", s["anchors"][0]) is None

    first = export(s, "op-r1", round_number=1)
    assert first.status_code == 201, first.text
    assert value(google, "original-1", s["anchors"][0]) == {"stringValue": "=1+1"}
    assert value(google, "original-2", s["anchors"][0]) == {"stringValue": "第二輪"}
    assert export(s, "op-r3", round_number=3).status_code in (404, 409, 422)


def test_round_info_names_each_rounds_source(clients, google):
    s = scenario(clients)
    assert [r["sourceKind"] for r in s["teacher"].get(f"{base(s)}/snapshot").json()["round"]["rounds"]] == ["XLSX"]


def test_correctness_mode_writes_each_part_from_its_own_winner_only_after_publication(clients, google, session):
    google.add_sheet(fixture_workbook(GROUP).read_bytes(), file_id="original-1")
    s = native_scenario(clients, google, start=False)
    assert s["teacher"].put(f"{base(s)}/mode", json={"mode": "CORRECTNESS"}).status_code == 200
    begin(s)
    q1 = s["questions"][0]
    assert submit_parts(s["a1"], s, q1, ["A 一", "A 二"]).status_code == 201
    assert submit_parts(s["b1"], s, q1, ["B 一", "B 二"]).status_code == 201
    assert end(s).status_code == 200

    def judge(group, part, verdict):
        body = {"questionId": q1["id"], "groupId": s["groups"][group]["id"], "partId": q1["parts"][part]["id"], "verdict": verdict}
        assert s["teacher"].put(f"{base(s)}/judgments", json=body).status_code == 200

    judge(0, 0, "WRONG")
    judge(0, 1, "CORRECT")
    judge(1, 0, "CORRECT")
    judge(1, 1, "CORRECT")
    early = export(s)
    assert early.status_code == 409 and early.json()["error"]["code"] == "NOT_PUBLISHED"
    assert google.count("write") == 0

    assert s["teacher"].post(f"{base(s)}/publish").status_code == 200
    done = export(s, "op-after")
    assert done.status_code == 201, done.text
    assert value(google, "original-1", "H5") == {"stringValue": "B 一"}
    assert value(google, "original-1", "H6") == {"stringValue": "A 二"}


# --- restore from the snapshot (GSW-R07, T182) -------------------------------

def test_restore_puts_back_the_snapshot_values_of_cells_still_holding_our_answers(clients, google, session):
    s = played(clients, google)
    done = export(s).json()
    google.edit_cell("original-1", "A1", "老師改了標題")
    restored = restore(s, done["id"])
    assert restored.status_code == 201, restored.text
    view = restored.json()
    assert view["status"] == "COMPLETE" and view["kind"] == "restore"
    assert view["restoredCells"] == 2 and view["keptCells"] == []
    snapshot = workbook_row(session).snapshot_id
    for anchor in s["anchors"][:2]:
        assert google.cell("original-1", anchor) == google.cell(snapshot, anchor)
    assert value(google, "original-1", "A1") == {"stringValue": "老師改了標題"}
    assert artifact_row(session, "NATIVE_RESTORE").status == "COMPLETE"


def test_restore_leaves_cells_someone_changed_after_the_write(clients, google):
    s = played(clients, google)
    done = export(s).json()
    google.edit_cell("original-1", s["anchors"][1], "老師改過的答案")
    view = restore(s, done["id"]).json()
    assert view["restoredCells"] == 1
    assert [cell["anchor"] for cell in view["keptCells"]] == [s["anchors"][1]]
    assert value(google, "original-1", s["anchors"][1]) == {"stringValue": "老師改過的答案"}
    assert value(google, "original-1", s["anchors"][0]) is None


def test_restore_is_safe_to_repeat_and_write_back_works_again_afterwards(clients, google):
    s = played(clients, google)
    done = export(s).json()
    first = restore(s, done["id"])
    again = restore(s, done["id"])
    assert again.status_code == 200 and again.json()["id"] == first.json()["id"]
    assert google.count("write") == 2  # one write-back, one restore
    assert restore(s, done["id"], operation="restore-2").json()["restoredCells"] == 0
    assert google.count("write") == 2
    rewritten = export(s, operation="op-again")
    assert rewritten.status_code == 201 and rewritten.json()["writtenCells"] == 2
    assert value(google, "original-1", s["anchors"][0]) == {"stringValue": "=1+1"}


def test_restore_needs_a_completed_write_back_and_the_owner(clients, google, session):
    s = played(clients, google)
    google.respond_once("write", 403)
    failed = export(s)
    assert failed.status_code == 403
    assert restore(s, str(artifact_row(session).id)).status_code == 409
    done = export(s, operation="op-2").json()
    assert restore({**s, "teacher": s["a1"]}, done["id"]).status_code == 401


# --- adapter rules ----------------------------------------------------------

def test_anchor_arithmetic():
    assert sheets_adapter.anchor_indexes("A1") == (0, 0)
    assert sheets_adapter.anchor_indexes("AA10") == (9, 26)
    assert [sheets_adapter.column_letters(i) for i in (0, 25, 26, 701, 702)] == ["A", "Z", "AA", "ZZ", "AAA"]


def test_differences_catch_value_type_format_and_stray_edits():
    def sheet(cells):
        return {"namedRanges": [], "sheets": [{"identity": "0:S", "title": "S", "sheetId": 1, "type": "GRID", "size": [10, 5], "merges": [], "rows": [], "columns": [], "cells": cells}]}

    source = sheet({"A1": {"v": {"stringValue": "題目"}}, "B1": {"f": {"bold": True}}, "B2": {}})
    write = [NativeWrite("0:S", "B1", "42")]
    good = sheet({"A1": {"v": {"stringValue": "題目"}}, "B1": {"v": {"stringValue": "42"}, "f": {"bold": True}}})
    assert sheets_adapter.differences(source, good, write) == []
    as_number = sheet({"A1": {"v": {"stringValue": "題目"}}, "B1": {"v": {"numberValue": 42}, "f": {"bold": True}}})
    assert sheets_adapter.differences(source, as_number, write) == ["0:S!B1:value"]
    lost_format = sheet({"A1": {"v": {"stringValue": "題目"}}, "B1": {"v": {"stringValue": "42"}}})
    assert sheets_adapter.differences(source, lost_format, write) == ["0:S!B1:format"]
    stray = sheet({"A1": {"v": {"stringValue": "改過"}}, "B1": {"v": {"stringValue": "42"}, "f": {"bold": True}}})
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
    kept = teacher.get(f"{base(activity)}/mapping").json()
    assert kept["warnings"]["outputFolderSharing"] == expected
    confirmed = teacher.post(f"{base(activity)}/mapping/confirm", json={"expectedRevision": kept["revision"]})
    assert confirmed.status_code == 200, confirmed.text
    assert confirmed.json()["warnings"]["outputFolderSharing"] == expected
    assert google.count("copy") == 1


def test_uploaded_workbooks_carry_no_folder_warning(clients):
    s = scenario(clients, start=False)
    preview = s["teacher"].get(f"{base(s)}/mapping").json()
    assert "outputFolderSharing" not in preview["warnings"]
