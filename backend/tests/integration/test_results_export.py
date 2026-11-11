"""T057: QF-M07 results and the completed workbook, from real activities through the real API."""
from __future__ import annotations

import hashlib
import io
import shutil
from urllib.parse import unquote

import openpyxl
import pytest
from sqlalchemy import select

from app.models import ExportArtifact, Workbook
from app.services import export as export_service
from app.services import xlsx_adapter as adapter
from app.storage.workbooks import StorageUnavailable
from tests.builders import end, join, scenario, submit, submit_parts, workbook_bytes
from tests.harness import fixture_workbook

qf = pytest.mark.qf
SINGLE = "軟工期末專案_單題_範例.xlsx"


def request_export(s, operation="op-1", kind="xlsx"):
    return s["teacher"].post(f"/api/teacher/activities/{s['id']}/exports", json={"kind": kind, "operationId": operation})


def download(s, export_id):
    return s["teacher"].get(f"/api/teacher/activities/{s['id']}/exports/{export_id}/download")


def sheet_of(data):
    return openpyxl.load_workbook(io.BytesIO(data)).worksheets[0]


def results(client, s):
    return client.get(f"/api/activities/{s['id']}/results")


# QF-M07-01 ---------------------------------------------------------------

@qf("QF-M07-01")
def test_only_the_first_group_wins_and_the_second_keeps_its_rank(clients):
    s = scenario(clients)
    question = s["questions"][0]
    submit(s["a1"], s, question, "A 答案")
    submit(s["b1"], s, question, "B 答案")
    end(s)
    view = results(s["a1"], s).json()
    first = view["questions"][0]
    assert first["winner"]["groupName"] == "第 1 組"
    assert [(x["groupName"], x["rank"], x["winner"]) for x in first["submissions"]] == [("第 1 組", 1, True), ("第 2 組", 2, False)]
    assert [x["answers"][0]["text"] for x in first["submissions"]] == ["A 答案", "B 答案"]


@qf("QF-M07-01")
def test_results_agree_with_the_teacher_monitor(clients):
    s = scenario(clients)
    question = s["questions"][1]
    submit(s["b1"], s, question, "B")
    submit(s["a1"], s, question, "A")
    end(s)
    monitor = s["teacher"].get(f"/api/teacher/activities/{s['id']}/snapshot").json()
    final = results(s["teacher"], s).json()
    pick = lambda body: [(x["groupId"], x["rank"]) for q in body["questions"] if q["id"] == question["id"] for x in q["submissions"]]
    assert pick(monitor) == pick(final)


# QF-M07-02 ---------------------------------------------------------------

@qf("QF-M07-02")
@qf("SK-PRIV01")
def test_teacher_can_read_results_any_time_students_only_after_end(clients):
    s = scenario(clients)
    submit(s["a1"], s, s["questions"][0], "A 機密答案")
    assert results(s["teacher"], s).status_code == 200
    for client in (s["a1"], s["b1"]):
        denied = results(client, s)
        assert denied.status_code == 403
        assert denied.json()["error"]["code"] == "RESULTS_NOT_PUBLIC"
        assert "A 機密答案" not in denied.text
    end(s)
    assert "A 機密答案" in results(s["b1"], s).text


@qf("QF-M07-02")
def test_students_cannot_read_results_before_start(clients):
    s = scenario(clients, start=False)
    assert results(s["a1"], s).status_code == 403


@qf("QF-M07-02")
def test_anonymous_and_other_activity_cannot_read_results(clients):
    s = scenario(clients)
    other = scenario(clients, a1="x1", a2="x2", b1="x3")
    end(s)
    end(other)
    assert results(clients("anonymous"), s).status_code == 401
    assert results(other["a1"], s).status_code == 404


@qf("QF-S04")
def test_existing_member_can_reconnect_and_read_results_new_visitor_gets_no_identity(clients):
    s = scenario(clients)
    end(s)
    assert results(s["a1"], s).status_code == 200
    group = s["groups"][0]
    late = clients("late")
    assert join(late, s["code"], group["id"], group["password"]).status_code == 409
    assert results(late, s).status_code == 401


def test_results_contain_no_secrets_or_internal_paths(clients):
    s = scenario(clients)
    end(s)
    text = results(s["a1"], s).text
    for group in s["groups"]:
        assert group["password"] not in text
    for word in ("storage", "verifier", "immutable", "acceptedEventSeq"):
        assert word not in text


# QF-M07-03 ---------------------------------------------------------------

@qf("QF-M07-03")
def test_question_without_submission_has_no_winner_or_fake_answer(clients):
    s = scenario(clients)
    submit(s["a1"], s, s["questions"][0], "答案")
    end(s)
    view = results(s["a1"], s).json()
    empty = view["questions"][1]
    assert empty["winner"] is None and empty["submissions"] == []
    assert empty["displayNumber"] == "2"


# QF-M07-04 and QF-M02-08 from a real activity -----------------------------

@qf("QF-M07-04")
@qf("QF-M02-08")
def test_export_fills_only_winner_answers_at_confirmed_cells(clients):
    s = scenario(clients)
    q1, q2 = s["questions"][:2]
    submit(s["a1"], s, q1, "A 最快")
    submit(s["b1"], s, q1, "B 較慢")
    submit(s["b1"], s, q2, "B 第二題")
    end(s)
    created = request_export(s)
    assert created.status_code == 201
    body = created.json()
    assert body["status"] == "COMPLETE" and body["noWinners"] is False
    sheet = sheet_of(download(s, body["id"]).content)
    assert sheet["G5"].value == "A 最快"
    assert sheet["G7"].value == "B 第二題"
    assert sheet["G9"].value is None and sheet["G15"].value is None


@qf("QF-M07-04")
@qf("SK-FMT01")
def test_exporting_twice_gives_the_same_answers_and_the_source_is_unchanged(clients, session, app):
    s = scenario(clients)
    submit(s["a1"], s, s["questions"][0], "答案")
    end(s)
    first = download(s, request_export(s, "op-1").json()["id"]).content
    second = download(s, request_export(s, "op-2").json()["id"]).content
    source = fixture_workbook(SINGLE).read_bytes()
    identity = adapter.parse_workbook(source).sheets[0].identity
    writes = [adapter.AnswerWrite(identity, "G5", "答案")]
    assert adapter.verify_output(source, first, writes) == []
    assert adapter.verify_output(source, second, writes) == []
    row = session.execute(select(Workbook)).scalars().one()
    assert hashlib.sha256(app.state.workbook_store.read(row.immutable_storage_key, row.original_hash)).hexdigest() == hashlib.sha256(source).hexdigest()
    assert hashlib.sha256(fixture_workbook(SINGLE).read_bytes()).hexdigest() == row.original_hash


@qf("QF-M07-04")
def test_corrected_mapping_is_what_the_export_uses(clients):
    from tests.builders import login_teacher, member_of, new_activity

    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    base = f"/api/teacher/activities/{activity['id']}"
    data = fixture_workbook("variants/formula_cells.xlsx").read_bytes()
    preview = teacher.post(f"{base}/workbooks", files={"file": ("f.xlsx", data, "application/octet-stream")}).json()
    questions = [
        {
            "displayNumber": q["displayNumber"], "worksheetIdentity": q["worksheetIdentity"],
            "parts": [{"label": p["label"], "anchor": "I7" if q["displayNumber"] == "2" else p["anchor"], "overwriteConfirmed": False} for p in q["parts"]],
        }
        for q in preview["questions"]
    ]
    saved = teacher.patch(f"{base}/mapping", json={"expectedRevision": preview["revision"], "questions": questions}).json()
    confirmed = teacher.post(f"{base}/mapping/confirm", json={"expectedRevision": saved["revision"]}).json()
    teacher.post(f"{base}/start", json={"mappingVersionId": confirmed["mappingVersionId"]})
    s = {**activity, "teacher": teacher, "mappingVersionId": confirmed["mappingVersionId"]}
    student = member_of(clients, s, "a1", 0)
    question = next(q for q in student.get(f"/api/activities/{s['id']}/self").json()["questions"] if q["displayNumber"] == "2")
    assert submit(student, s, question, "校正後的格子").status_code == 201
    end(s)
    sheet = sheet_of(download(s, request_export(s).json()["id"]).content)
    assert sheet["I7"].value == "校正後的格子"
    assert sheet["G7"].value == "=1+1"
    assert sheet["J2"].value == "=SUM(1,2)"


@qf("QF-S08")
@pytest.mark.parametrize("answer", ["=1+1", "@SUM(A1:A2)", "<b>粗體</b>", "  前後空白  ", "第一行\n第二行"])
def test_exported_answers_stay_literal_text(clients, answer):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], answer).status_code == 201
    end(s)
    cell = sheet_of(download(s, request_export(s).json()["id"]).content)["G5"]
    assert cell.value == answer and cell.data_type == "s"
    assert results(s["a1"], s).json()["questions"][0]["submissions"][0]["answers"][0]["text"] == answer


def test_long_answer_changes_no_layout(clients):
    s = scenario(clients)
    submit(s["a1"], s, s["questions"][0], "長" * 2000)
    end(s)
    output = sheet_of(download(s, request_export(s).json()["id"]).content)
    source = sheet_of(fixture_workbook(SINGLE).read_bytes())
    assert output.row_dimensions[5].height == source.row_dimensions[5].height
    assert output.column_dimensions["G"].width == source.column_dimensions["G"].width
    assert output["G5"].alignment.wrap_text == source["G5"].alignment.wrap_text


def test_activity_with_no_submissions_can_export_with_a_notice(clients):
    s = scenario(clients)
    end(s)
    body = request_export(s).json()
    assert body["status"] == "COMPLETE" and body["noWinners"] is True
    assert sheet_of(download(s, body["id"]).content)["G5"].value is None


def test_known_lost_objects_are_listed_with_the_export(clients):
    from tests.integration.test_mapping import zip_with
    from tests.builders import login_teacher, member_of, new_activity

    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    base = f"/api/teacher/activities/{activity['id']}"
    data = zip_with(fixture_workbook(SINGLE).read_bytes(), {"xl/media/image1.png": b"\x89PNG"})
    preview = teacher.post(f"{base}/workbooks", files={"file": ("i.xlsx", data, "application/octet-stream")}).json()
    confirmed = teacher.post(f"{base}/mapping/confirm", json={"expectedRevision": preview["revision"], "acknowledgedWarnings": True}).json()
    teacher.post(f"{base}/start", json={"mappingVersionId": confirmed["mappingVersionId"]})
    s = {**activity, "teacher": teacher, "mappingVersionId": confirmed["mappingVersionId"]}
    end(s)
    body = request_export(s).json()
    assert body["status"] == "COMPLETE"
    assert body["unpreservedObjects"] == ["圖片：image1.png"]
    assert teacher.get(f"{base}/exports/{body['id']}").json()["unpreservedObjects"] == ["圖片：image1.png"]


def test_download_uses_the_original_name_with_a_suffix(clients):
    s = scenario(clients)
    end(s)
    response = download(s, request_export(s).json()["id"])
    disposition = response.headers["content-disposition"]
    assert "notes_完成版.xlsx" in unquote(disposition)
    assert response.headers["content-type"].startswith("application/vnd.openxmlformats")
    assert "\n" not in disposition


def test_same_operation_id_returns_the_same_export(clients, session):
    s = scenario(clients)
    end(s)
    first, again = request_export(s, "same"), request_export(s, "same")
    assert first.status_code == 201 and again.status_code == 200
    assert first.json()["id"] == again.json()["id"]
    assert len(session.execute(select(ExportArtifact)).all()) == 1


# Refusals and failures ----------------------------------------------------

@pytest.mark.parametrize("started", [False, True])
def test_export_is_refused_before_end(clients, started, session):
    s = scenario(clients, start=started)
    response = request_export(s)
    assert response.status_code == 409
    assert session.execute(select(ExportArtifact)).first() is None


@pytest.mark.parametrize("kind", ["sheets", "pdf"])
def test_other_export_kinds_are_not_available_in_this_round(clients, kind):
    s = scenario(clients)
    end(s)
    assert request_export(s, kind=kind).status_code == 422


def test_csv_is_not_an_export_job_but_a_separate_download(clients):
    """"csv" left the list above on 2026-11-12: results CSV is now served by
    GET .../results.csv (test_csv_export.py), so POST exports still refuses it, with a pointer."""
    s = scenario(clients)
    end(s)
    response = request_export(s, kind="csv")
    assert response.status_code == 422
    assert "results.csv" in response.json()["error"]["message"]


@qf("SK-AUTH01")
def test_export_endpoints_are_owner_only(clients):
    s = scenario(clients)
    other = scenario(clients, a1="x1", a2="x2", b1="x3")
    end(s)
    end(other)
    export_id = request_export(s).json()["id"]
    base = f"/api/teacher/activities/{s['id']}/exports"
    for client in (clients("anonymous"), s["a1"]):
        assert client.post(base, json={"kind": "xlsx", "operationId": "x"}).status_code == 401
        assert client.get(f"{base}/{export_id}").status_code == 401
        assert client.get(f"{base}/{export_id}/download").status_code == 401
    cross = f"/api/teacher/activities/{other['id']}/exports/{export_id}"
    assert s["teacher"].get(cross).status_code == 404
    assert s["teacher"].get(f"{cross}/download").status_code == 404


@qf("SK-REC02")
@qf("QF-M02-10")
def test_missing_source_fails_the_export_without_a_substitute(clients, session, app):
    s = scenario(clients)
    end(s)
    row = session.execute(select(Workbook)).scalars().one()
    path = app.state.workbook_store.path_for(row.immutable_storage_key)
    path.chmod(0o600)
    path.unlink()
    response = request_export(s)
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "EXPORT_UNAVAILABLE"
    session.expire_all()
    artifact = session.execute(select(ExportArtifact)).scalars().one()
    assert artifact.status == "FAILED" and artifact.path is None and artifact.error_code
    assert download(s, artifact.id).status_code == 404


@qf("SK-REC02")
def test_changed_source_fails_the_export(clients, session, app):
    s = scenario(clients)
    end(s)
    row = session.execute(select(Workbook)).scalars().one()
    path = app.state.workbook_store.path_for(row.immutable_storage_key)
    path.chmod(0o600)
    path.write_bytes(b"tampered")
    assert request_export(s).status_code == 503


@qf("SK-FAIL05")
def test_disk_full_gives_no_partial_download_and_keeps_the_source(clients, session, app, monkeypatch):
    s = scenario(clients)
    end(s)
    row = session.execute(select(Workbook)).scalars().one()

    def full(_data):
        raise StorageUnavailable("full")

    monkeypatch.setattr(app.state.export_store, "put", full)
    response = request_export(s)
    assert response.status_code == 503
    monkeypatch.undo()
    session.expire_all()
    artifact = session.execute(select(ExportArtifact)).scalars().one()
    assert artifact.status == "FAILED" and artifact.path is None
    assert download(s, artifact.id).status_code == 404
    assert app.state.workbook_store.read(row.immutable_storage_key, row.original_hash) == workbook_bytes(6)


@qf("QF-M02-10")
def test_failed_comparison_is_not_offered_as_complete(clients, session, monkeypatch):
    s = scenario(clients)
    end(s)
    monkeypatch.setattr(export_service.xlsx_adapter, "verify_output", lambda *_: ["學習單：C5 的格式被更動"])
    response = request_export(s)
    assert response.status_code == 503
    monkeypatch.undo()
    session.expire_all()
    artifact = session.execute(select(ExportArtifact)).scalars().one()
    assert artifact.status == "FAILED" and artifact.path is None


def test_failed_export_can_be_tried_again_with_a_new_operation(clients, session, app):
    s = scenario(clients)
    submit(s["a1"], s, s["questions"][0], "答案")
    end(s)
    row = session.execute(select(Workbook)).scalars().one()
    path = app.state.workbook_store.path_for(row.immutable_storage_key)
    backup = path.with_name("backup.bin")
    shutil.copyfile(path, backup)
    path.chmod(0o600)
    path.unlink()
    assert request_export(s, "first").status_code == 503
    shutil.copyfile(backup, path)
    retried = request_export(s, "second")
    assert retried.status_code == 201
    assert sheet_of(download(s, retried.json()["id"]).content)["G5"].value == "答案"


# QF-S03: group questions (P1) ------------------------------------------------

GROUP = "軟工期末專案_題組_範例.xlsx"


@qf("QF-S03")
@qf("QF-M02-08")
def test_group_winner_answers_all_come_from_one_submission_and_labels_are_kept(clients):
    s = scenario(clients, workbook=fixture_workbook(GROUP).read_bytes())
    q1, q2, q3, _ = s["questions"]
    assert submit_parts(s["a1"], s, q1, ["A 第一小題", "A 第二小題"]).status_code == 201
    assert submit_parts(s["b1"], s, q1, ["B 第一小題", "B 第二小題"]).status_code == 201
    assert submit_parts(s["b1"], s, q2, ["B 二之一", "=1+1"]).status_code == 201
    assert submit(s["a1"], s, q3, "A 第三題").status_code == 201
    end(s)

    view = results(s["b1"], s).json()["questions"]
    assert view[0]["winner"]["groupName"] == "第 1 組"
    assert [(a["label"], a["text"]) for a in view[0]["submissions"][0]["answers"]] == [("（1）", "A 第一小題"), ("（2）", "A 第二小題")]

    created = request_export(s)
    assert created.status_code == 201, created.text
    sheet = sheet_of(download(s, created.json()["id"]).content)
    assert (sheet["H5"].value, sheet["H6"].value) == ("A 第一小題", "A 第二小題")
    assert (sheet["H8"].value, sheet["H9"].value) == ("B 二之一", "=1+1")
    assert sheet["H9"].data_type == "s"
    assert sheet["G11"].value == "A 第三題" and sheet["G13"].value is None
    assert [sheet[c].value for c in ("G5", "G6", "G8", "G9")] == ["（1）", "（2）", "（1）", "（2）"]
